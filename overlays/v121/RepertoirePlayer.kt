package ru.keyquest.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.os.Handler
import android.os.Looper
import android.os.SystemClock
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView
import ru.keyquest.core.MidiEvent
import ru.keyquest.core.RepertoireNote
import ru.keyquest.core.RepertoirePlayed
import ru.keyquest.core.RepertoireRepeat
import ru.keyquest.core.RepertoireScore

/** Separate demonstration and answer phases. The teacher never feeds the grader. */
internal class RepertoirePlayer(
    context:Context,private val score:RepertoireScore,private val ready:()->Boolean,
    private val sound:(Int)->()->Unit,private val withAudio:(RepertoirePlayer)->Unit,
    private val exit:()->Unit
):LinearLayout(context){
    private enum class Phase{IDLE,DEMO,WAIT,ANSWER,RETRY,COMPLETE}
    private var phase=Phase.IDLE
    private val handler=Handler(Looper.getMainLooper())
    private val preferences=context.getSharedPreferences("repertoire_learning_v1",Context.MODE_PRIVATE)
    private val key=score.source+"|"+score.title
    private var stage=preferences.getInt(key,1).coerceIn(1,score.onsets.size)
    private var target=score.prefix(stage)
    private var demoStart=0L
    private var answerStart:Long?=null
    private var pendingCheck=false
    private val playing=mutableMapOf<Int,()->Unit>()
    private val physical=mutableMapOf<Int,MutableSet<Int>>()
    private val starts=mutableMapOf<Int,Long>()
    private val played=mutableListOf<RepertoirePlayed>()
    private val staff=RepertoireStaff(context,score)
    private val keys=KeyboardView(context,28,103,false)
    private val status=TextView(context).apply{setTextColor(0xffe6d3a2.toInt());textSize=13f;gravity=Gravity.CENTER_VERTICAL}
    private val title=TextView(context).apply{setTextColor(Color.WHITE);textSize=15f;maxLines=1;gravity=Gravity.CENTER_VERTICAL}
    private val startButton=Button(context).apply{isAllCaps=false;text="Старт";setOnClickListener{withAudio(this@RepertoirePlayer)}}
    private val pauseButton=Button(context).apply{isAllCaps=false;text="Стоп";setOnClickListener{stop();message("Остановлено. Нажми Старт для повторения этапа.")}}
    init{
        orientation=VERTICAL
        setBackgroundColor(0xff101b31.toInt())
        tag="repertoire-player"
        val row=LinearLayout(context).apply{orientation=HORIZONTAL;gravity=Gravity.CENTER_VERTICAL}
        row.addView(Button(context).apply{isAllCaps=false;text="‹ Библиотека";setOnClickListener{exit()}},LayoutParams(-2,-2))
        row.addView(title,LayoutParams(0,-2,1f))
        row.addView(startButton,LayoutParams(-2,-2))
        row.addView(pauseButton,LayoutParams(-2,-2))
        addView(row,LayoutParams(-1,-2))
        addView(status,LayoutParams(-1,-2))
        addView(staff,LayoutParams(-1,0,1.8f))
        addView(keys,LayoutParams(-1,0,1f))
        title.text=score.title+" · "+score.composer
        message("Подключи MIDI. Нажми Старт.")
    }
    private fun message(value:String){
        status.text="Этап "+stage+" / "+score.onsets.size+"  ·  "+value
    }
    private fun highlight(){keys.pressed=when(phase){
        Phase.DEMO->playing.keys.toSet()
        else->physical.keys.toSet()
    };keys.invalidate()}
    private fun releaseAudio(){playing.values.toList().forEach{runCatching{it()}};playing.clear()}
    fun stop(){
        handler.removeCallbacksAndMessages(null)
        releaseAudio();physical.clear();starts.clear();played.clear()
        answerStart=null;pendingCheck=false
        phase=Phase.IDLE;staff.time=0L;highlight()
    }
    override fun onDetachedFromWindow(){stop();super.onDetachedFromWindow()}
    override fun onWindowVisibilityChanged(visibility:Int){
        super.onWindowVisibilityChanged(visibility)
        if(visibility!=VISIBLE&&phase!=Phase.IDLE&&phase!=Phase.COMPLETE){stop();message("Пауза")}
    }
    fun begin(){
        stop()
        if(!ready()){message("MIDI не подключено. Вернись в библиотеку и открой MIDI.");return}
        demo()
    }
    private fun demo(){
        handler.removeCallbacksAndMessages(null);releaseAudio()
        starts.clear();played.clear();answerStart=null;pendingCheck=false
        if(!ready()){stop();message("MIDI отключено");return}
        phase=Phase.DEMO
        target=score.prefix(stage)
        staff.targetEnd=target.maxOf{it.end}
        staff.time=0
        message("Слушай и смотри")
        demoStart=SystemClock.uptimeMillis()+350
        data class Edge(val at:Long,val pitch:Int,val on:Boolean)
        val edges=target.flatMap{listOf(Edge(it.start,it.pitch,true),Edge(it.end,it.pitch,false))}
            .sortedWith(compareBy<Edge>{it.at}.thenBy{it.on})
        var i=0
        fun next(){
            if(phase!=Phase.DEMO||i>=edges.size)return
            val at=edges[i].at
            handler.postAtTime({
                if(phase==Phase.DEMO){
                    while(i<edges.size&&edges[i].at==at){
                        val e=edges[i++]
                        if(e.on){playing.remove(e.pitch)?.invoke();playing[e.pitch]=sound(e.pitch)}
                        else playing.remove(e.pitch)?.invoke()
                    }
                    highlight()
                    next()
                }
            },demoStart+at)
        }
        next()
        handler.postAtTime({
            if(phase==Phase.DEMO){
                releaseAudio();phase=Phase.WAIT;staff.time=0
                message(if(physical.isEmpty())"Твоя очередь. Начни с первой ноты." else "Отпусти все клавиши.")
                highlight()
            }
        },demoStart+target.maxOf{it.end}+300)
        clock()
    }
    private fun clock(){
        if(phase==Phase.IDLE||phase==Phase.COMPLETE)return
        if(!ready()){stop();message("MIDI отключено. Этап не зачтён.");return}
        val now=SystemClock.uptimeMillis()
        staff.time=when(phase){
            Phase.DEMO->(now-demoStart).coerceAtLeast(0)
            Phase.ANSWER->answerStart?.let{now-it}?:0
            else->0
        }
        handler.postDelayed({clock()},16)
    }
    private fun finishAttempt(){
        if(phase!=Phase.ANSWER)return
        val result=RepertoireRepeat.assess(target,played)
        val success=result.ok&&physical.isEmpty()&&starts.isEmpty()
        handler.removeCallbacksAndMessages(null)
        phase=Phase.RETRY
        if(success&&stage==score.onsets.size){
            phase=Phase.COMPLETE;preferences.edit().remove(key).apply()
            message("Произведение пройдено!");return
        }
        if(success){
            stage++
            preferences.edit().putInt(key,stage).apply()
            message("Верно! Добавляем следующий удар.")
        }else message("Ошибка: "+if(result.ok)"не отпущены клавиши" else result.message)
        handler.postDelayed({demo()},850)
    }
    fun event(e:MidiEvent){
        val now=SystemClock.uptimeMillis()
        when(e){
            is MidiEvent.NoteOn->{
                if(e.velocity<=0){off(e.note,e.channel,now);return}
                val wasEmpty=physical.isEmpty()
                val channels=physical.getOrPut(e.note){mutableSetOf()}
                val newPitch=channels.isEmpty()
                channels.add(e.channel)
                if(phase==Phase.WAIT&&wasEmpty&&newPitch){
                    phase=Phase.ANSWER;answerStart=now
                    message("Повтори всю комбинацию")
                    handler.postDelayed({finishAttempt()},target.maxOf{it.end}+900)
                }
                if(phase==Phase.ANSWER&&newPitch){
                    starts[e.note]=now-(answerStart?:now)
                }
            }
            is MidiEvent.NoteOff->off(e.note,e.channel,now)
            is MidiEvent.Control->if(e.number in listOf(120,123)){
                if(phase==Phase.ANSWER){stop();message("MIDI сброшено. Начни этап заново.");return}
                physical.values.forEach{it.remove(e.channel)}
                physical.entries.removeAll{it.value.isEmpty()}
            }
        }
        highlight()
    }
    private fun off(note:Int,channel:Int,now:Long){
        val channels=physical[note]?:return
        if(!channels.remove(channel)||channels.isNotEmpty())return
        physical.remove(note)
        if(phase==Phase.ANSWER){
            val start=starts.remove(note)?:return
            played.add(RepertoirePlayed(note,start,now-(answerStart?:now)))
            if(played.size>=target.size&&physical.isEmpty()&&!pendingCheck){
                pendingCheck=true
                handler.postDelayed({finishAttempt()},150)
            }
        }
        highlight()
    }
}

/** Native two-staff timing preview. Source pitches, accidentals and note values
 * are preserved; this is intentionally not a complete engraving engine. */
private class RepertoireStaff(context:Context,private val score:RepertoireScore):View(context){
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    private val first=score.onsets.first()
    private val notes=score.notes.sortedBy{it.start}
    var targetEnd=score.prefix(1).maxOf{it.end}
    var time=0L
        set(value){field=value;invalidate()}
    override fun onDraw(c:Canvas){
        val w=width.toFloat();val h=height.toFloat()
        if(w<=0||h<=0)return
        c.drawColor(0xfff8f3e8.toInt())
        val left=42f*resources.displayMetrics.density
        val right=w-10f
        val gap=(h/22f).coerceIn(5f,18f)
        val bass=h*.82f
        val treble=h*.42f
        val window=6000L
        val visibleStart=(time-window/3).coerceAtLeast(0)
        fun x(ms:Long)=left+(right-left)*(ms-visibleStart).toFloat()/window
        p.style=Paint.Style.FILL
        p.color=0xff252a36.toInt();p.strokeWidth=1.1f
        for(bottom in listOf(treble,bass))for(i in 0..4)c.drawLine(left-12,bottom-i*gap,right,bottom-i*gap,p)
        p.textSize=gap*1.7f
        c.drawText("G",left-27,treble-1.6f*gap,p);c.drawText("F",left-27,bass-1.6f*gap,p)
        c.save();c.clipRect(left,0f,right,h)
        for(n in notes){
            val start=n.start-first;val end=n.end-first
            if(start>visibleStart+window)break
            if(end<visibleStart)continue
            val bottom=if(n.staff==1)treble else bass
            val base=if(n.staff==1)30 else 18
            val pos=n.octave*7+n.step-base
            val y=bottom-pos*gap/2
            val xx=x(start)
            p.color=if(start<=time&&time<end)0xff177e84.toInt() else if(start<targetEnd)0xff27364b.toInt() else 0xff8a8b91.toInt()
            val color=p.color
            p.alpha=42;c.drawRect(xx,y-gap*.32f,x(end),y+gap*.32f,p);p.alpha=255
            if(pos<0)for(l in -2 downTo pos step 2){val yy=bottom-l*gap/2;c.drawLine(xx-gap*.85f,yy,xx+gap*.85f,yy,p)}
            if(pos>8)for(l in 10..pos step 2){val yy=bottom-l*gap/2;c.drawLine(xx-gap*.85f,yy,xx+gap*.85f,yy,p)}
            p.color=color
            if(n.alter!=0){
                p.textSize=gap*1.6f
                c.drawText(if(n.alter>0)"♯".repeat(n.alter) else "♭".repeat(-n.alter),xx-gap*1.65f,y+gap*.5f,p)
            }
            val hollow=n.type in listOf("whole","half")
            p.style=if(hollow)Paint.Style.STROKE else Paint.Style.FILL
            c.drawOval(xx-gap*.56f,y-gap*.35f,xx+gap*.56f,y+gap*.35f,p)
            p.style=Paint.Style.FILL
            if(n.type!="whole"){
                val down=pos>=4;val sx=xx+if(down)-gap*.5f else gap*.5f
                val sy=y+if(down)3.0f*gap else -3.0f*gap
                c.drawLine(sx,y,sx,sy,p)
                val flags=when(n.type){"eighth"->1;"16th"->2;"32nd"->3;else->0}
                for(f in 0 until flags){val a=sy+if(down)-f*gap*.7f else f*gap*.7f;c.drawLine(sx,a,sx+gap*.8f,a+if(down)-gap*.7f else gap*.7f,p)}
            }
            for(dot in 0 until n.dots.coerceAtMost(3))c.drawCircle(xx+gap*(.85f+dot*.45f),y-gap*.25f,gap*.12f,p)
        }
        val cursor=x(time)
        p.color=0x6636a1a8;c.drawRect(cursor-5,0f,right.coerceAtMost(cursor+5),h,p)
        p.color=0xff18848a.toInt();p.strokeWidth=2f;c.drawLine(cursor,0f,cursor,h,p)
        c.restore()
    }
}
