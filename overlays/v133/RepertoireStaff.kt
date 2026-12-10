package ru.keyquest.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.view.View
import ru.keyquest.core.RepertoireScore
import ru.keyquest.core.WrittenBar
import ru.keyquest.core.WrittenClef
import ru.keyquest.core.WrittenGlyph

/** A time-proportional score reader, not a print engraving engine. */
internal class RepertoireStaff(context:Context,private val score:RepertoireScore):View(context){
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    private val ink=0xff252b38.toInt()
    private val teal=0xff177e84.toInt()
    private val gray=0xff85858b.toInt()
    private val first=score.onsets.first()
    private val notation=score.notation
    private val original=notation?.sourceWritten==true
    private val bars=notation?.bars.orEmpty()
    private val steps=listOf(0,0,1,1,2,3,3,4,4,5,5,6)
    private val alterations=listOf(0,1,0,1,0,0,1,0,1,0,1,0)
    private fun barAt(at:Long):WrittenBar?{
        var lo=0;var hi=bars.size-1
        while(lo<=hi){val mid=(lo+hi)/2;if(bars[mid].start<=at)lo=mid+1 else hi=mid-1}
        return bars.getOrNull(hi)
    }
    private fun sign(a:Int)=when(a){-2->"flat-flat";-1->"flat";0->"natural";1->"sharp";2->"double-sharp";else->""}
    private fun generated():List<WrittenGlyph>{
        val state=mutableMapOf<Triple<Int,Int,Int>,Int>()
        var barStart:Long?=null
        return score.notes.sortedWith(compareBy<ru.keyquest.core.RepertoireNote>{it.start}.thenBy{it.pitch}).map{n->
            val start=barAt(n.start)?.start
            if(start!=barStart){state.clear();barStart=start}
            val written=(n.octave+1)*12+listOf(0,2,4,5,7,9,11)[n.step]+n.alter
            val step=if(written==n.pitch)n.step else steps[n.pitch%12]
            val octave=if(written==n.pitch)n.octave else n.pitch/12-1
            val alter=if(written==n.pitch)n.alter else alterations[n.pitch%12]
            val k=Triple(n.staff,step,octave)
            val previous=state[k]?:0
            state[k]=alter
            WrittenGlyph(n.start,n.end,n.staff,"",step,octave,alter,n.type,n.dots,accidental=if(previous==alter)"" else sign(alter))
        }+notation?.glyphs.orEmpty().filter{it.rest}
    }
    private val glyphs=(if(original)notation!!.glyphs else generated()).sortedBy{it.start}
    private data class Chord(val at:Long,val staff:Int,val voice:String,val notes:List<WrittenGlyph>)
    private val chords=glyphs.filter{!it.rest}.groupBy{Triple(it.start,it.staff,it.voice)}.map{(k,v)->Chord(k.first,k.second,k.third,v.sortedBy{it.octave*7+it.step})}.sortedBy{it.at}
    private val rests=glyphs.filter{it.rest}
    private val activeStaff=if(glyphs.any{it.staff==2})listOf(1,2) else listOf(1)
    private data class Tie(val a:WrittenGlyph,val b:WrittenGlyph)
    private val ties=if(original)glyphs.filter{!it.rest}.groupBy{Triple(it.staff,it.step,it.octave)}.values.flatMap{group->
        group.filter{it.tieStart}.mapNotNull{a->
            val matches=group.filter{it.tieStop&&it.alter==a.alter&&it.start==a.end}
            val b=matches.singleOrNull{it.voice==a.voice}?:matches.singleOrNull()
            b?.let{Tie(a,it)}
        }
    } else emptyList()
    private data class BeamGroup(val chords:List<Chord>)
    private val beamGroups=if(original)chords.groupBy{it.staff to it.voice}.values.flatMap{seq->
        val result=mutableListOf<BeamGroup>();val current=mutableListOf<Chord>()
        for(chord in seq){
            val beam=chord.notes.firstNotNullOfOrNull{it.beams[1]}
            when(beam){
                "begin"->{current.clear();current.add(chord)}
                "continue"->if(current.isNotEmpty())current.add(chord)
                "end"->if(current.isNotEmpty()){current.add(chord);result.add(BeamGroup(current.toList()));current.clear()}
                else->current.clear()
            }
        }
        result
    } else emptyList()
    private val beamed=beamGroups.flatMap{it.chords}.toSet()
    private val beamDirection=beamGroups.flatMap{g->
        val down=g.chords.flatMap{it.notes}.map{position(it)}.average()>=4
        g.chords.map{it to down}
    }.toMap()
    var targetEnd=score.prefix(1).maxOf{it.end}
        set(value){field=value;invalidate()}
    var time=0L
        set(value){field=value;invalidate()}
    init{tag="repertoire-staff";contentDescription=if(original)"Исходная нотная запись" else "Учебная нотная запись"}
    private fun clef(staff:Int,at:Long):WrittenClef =
        if(original)barAt(at)?.clefs?.get(staff)?:defaultClef(staff) else defaultClef(staff)
    private fun defaultClef(staff:Int)=if(staff==1)WrittenClef("G",2) else WrittenClef("F",4)
    private fun position(n:WrittenGlyph):Int{
        val clef=clef(n.staff,n.start)
        // G4 and F3 identify their respective clef lines, counted from bottom.
        val reference=if(clef.sign=="G")32 else 24
        val base=reference+clef.octaveChange*7-(clef.line-1)*2
        return n.octave*7+n.step-base
    }
    private fun drawText(c:Canvas,text:String,x:Float,y:Float,size:Float,color:Int=ink){
        p.style=Paint.Style.FILL;p.color=color;p.textSize=size;p.textAlign=Paint.Align.LEFT
        c.drawText(text,x,y,p)
    }
    private fun accidental(value:String)=when(value){
        "sharp"->"♯";"flat"->"♭";"natural"->"♮";"double-sharp","sharp-sharp"->"×";"flat-flat","double-flat"->"♭♭"
        else->""
    }
    private fun rest(c:Canvas,n:WrittenGlyph,x:Float,bottom:Float,g:Float,color:Int){
        p.color=color;p.style=Paint.Style.FILL;p.strokeWidth=g*.13f
        val y=bottom-2*g
        when(n.type){
            "whole"->c.drawRect(x-g*.48f,y-g*1.02f,x+g*.48f,y-g*.55f,p)
            "half"->c.drawRect(x-g*.48f,y-g*.45f,x+g*.48f,y,p)
            else->{
                val symbol=when(n.type){"quarter"->"\uD834\uDD3D";"eighth"->"\uD834\uDD3E";"16th"->"\uD834\uDD3F";"32nd"->"\uD834\uDD40";"64th"->"\uD834\uDD41";else->""}
                if(symbol.isNotEmpty()&&p.hasGlyph(symbol)){drawText(c,symbol,x-g*.5f,y+g*.65f,g*3f,color)}
                else if(n.type=="quarter"){
                    val path=Path().apply{moveTo(x+g*.15f,y-g*1.35f);lineTo(x-g*.28f,y-g*.5f);lineTo(x+g*.3f,y+g*.2f);lineTo(x-g*.2f,y+g*.75f);quadTo(x-g*.45f,y+g*1.2f,x+g*.2f,y+g*1.4f)}
                    p.style=Paint.Style.STROKE;c.drawPath(path,p);p.style=Paint.Style.FILL
                }else if(n.type in listOf("eighth","16th","32nd","64th","128th")){
                    val flags=flagCount(n.type)
                    c.drawLine(x+g*.35f,y-g*.8f,x-g*.3f,y+g*1.4f,p)
                    repeat(flags){i->val yy=y-g*.7f+i*g*.45f;c.drawCircle(x-g*.2f,yy,g*.2f,p);c.drawLine(x-g*.2f,yy,x+g*.2f,yy+g*.2f,p)}
                }else drawText(c,"пауза",x-g*.7f,y,g*.85f,color)
            }
        }
        repeat(n.dots.coerceIn(0,3)){i->c.drawCircle(x+g*(.8f+i*.35f),y-g*.2f,g*.10f,p)}
    }
    private fun flagCount(type:String)=when(type){"eighth"->1;"16th"->2;"32nd"->3;"64th"->4;"128th"->5;else->0}
    override fun onDraw(c:Canvas){
        val w=width.toFloat();val h=height.toFloat()
        if(w<=0||h<=0)return
        val density=resources.displayMetrics.density
        c.drawColor(0xfffaf7ee.toInt())
        val gap=(h/(if(activeStaff.size==2)25f else 16f)).coerceIn(4f,15f*density)
        fun bottom(staff:Int)=if(activeStaff.size==1)h*.63f else if(staff==1)h*.40f else h*.84f
        val left=(gap*12.3f).coerceAtMost(w*.37f)
        val right=w-gap*.8f
        val musicLeft=left+gap*2.1f
        if(right<=musicLeft)return
        val window=6000L
        val start=(time-window/3).coerceAtLeast(-first)
        val finish=start+window
        fun x(at:Long)=musicLeft+(right-musicLeft)*(at-first-start).toFloat()/window
        fun y(n:WrittenGlyph)=bottom(n.staff)-position(n)*gap/2
        fun noteColor(n:WrittenGlyph):Int{
            val a=n.start-first;val b=n.end-first
            return if(a<=time&&time<b&&a<targetEnd)teal else if(a<targetEnd)ink else gray
        }
        fun down(chord:Chord)=beamDirection[chord]?: (chord.notes.map{position(it)}.average()>=4)
        fun headX(chord:Chord,n:WrittenGlyph):Float{
            val index=chord.notes.indexOf(n)
            val adjacent=index>0&&position(n)-position(chord.notes[index-1])==1
            return x(n.start)+if(adjacent)gap*(if(down(chord))-.9f else .9f) else 0f
        }
        fun stemX(chord:Chord)=x(chord.at)+if(down(chord))-gap*.46f else gap*.46f
        fun stemY(chord:Chord):Float{
            val ys=chord.notes.map{y(it)}
            return if(down(chord))ys.maxOrNull()!!+gap*2.9f else ys.minOrNull()!!-gap*2.9f
        }
        p.strokeWidth=gap*.085f;p.style=Paint.Style.FILL
        p.color=ink
        for(staff in activeStaff)for(i in 0..4)c.drawLine(gap*.5f,bottom(staff)-i*gap,right,bottom(staff)-i*gap,p)
        if(activeStaff.size==2)c.drawLine(gap*.5f,bottom(1)-4*gap,gap*.5f,bottom(2),p)
        c.save();c.clipRect(left,0f,right,h)
        for(bar in bars){
            if(bar.end-first<start)continue
            if(bar.start-first>finish)break
            val xx=x(bar.start)-gap*1.3f
            p.color=ink;p.strokeWidth=gap*.10f
            c.drawLine(xx,bottom(activeStaff.first())-4*gap,xx,bottom(activeStaff.last()),p)
            drawText(c,bar.number,xx+gap*.2f,gap*1.2f,gap*.9f,gray)
        }
        if(bars.isNotEmpty()){
            val xx=x(bars.last().end)
            p.color=ink;p.strokeWidth=gap*.16f
            c.drawLine(xx,bottom(activeStaff.first())-4*gap,xx,bottom(activeStaff.last()),p)
        }
        for(r in rests){
            if(r.start-first>finish)break
            if(r.end-first>=start)rest(c,r,x(r.start),bottom(r.staff),gap,noteColor(r))
        }
        for(chord in chords){
            if(chord.at-first>finish)break
            if(chord.notes.all{it.end-first<start})continue
            val stemDown=down(chord)
            for(n in chord.notes){
                val pos=position(n);val xx=headX(chord,n);val yy=y(n)
                val color=noteColor(n)
                p.color=color;p.strokeWidth=gap*.10f
                if(pos<0)for(l in -2 downTo pos step 2){val q=bottom(n.staff)-l*gap/2;c.drawLine(xx-gap*.8f,q,xx+gap*.8f,q,p)}
                if(pos>8)for(l in 10..pos step 2){val q=bottom(n.staff)-l*gap/2;c.drawLine(xx-gap*.8f,q,xx+gap*.8f,q,p)}
                val mark=accidental(n.accidental)
                if(mark.isNotEmpty())drawText(c,mark,xx-gap*(if(mark.length>1)2.2f else 1.65f),yy+gap*.45f,gap*1.65f,color)
                val hollow=n.type in listOf("whole","half","breve")
                c.save();c.rotate(-15f,xx,yy)
                p.color=color;p.style=if(hollow)Paint.Style.STROKE else Paint.Style.FILL;p.strokeWidth=gap*.16f
                c.drawOval(xx-gap*.56f,yy-gap*.35f,xx+gap*.56f,yy+gap*.35f,p)
                c.restore();p.style=Paint.Style.FILL
                repeat(n.dots.coerceIn(0,3)){i->c.drawCircle(xx+gap*(.85f+i*.38f),yy-gap*.23f,gap*.12f,p)}
            }
            if(chord.notes.any{it.type!="whole"&&it.type!="breve"}){
                val xx=stemX(chord)
                val yy=if(stemDown)chord.notes.minOf{y(it)} else chord.notes.maxOf{y(it)}
                val sy=stemY(chord)
                p.color=noteColor(chord.notes.first());p.strokeWidth=gap*.11f
                c.drawLine(xx,yy,xx,sy,p)
                if(chord !in beamed)repeat(chord.notes.maxOf{flagCount(it.type)}){i->
                    val off=if(stemDown)-i*gap*.62f else i*gap*.62f
                    val flag=Path().apply{moveTo(xx,sy+off);quadTo(xx+gap*.95f,sy+off+(if(stemDown)-gap*.5f else gap*.5f),xx+gap*.8f,sy+off+(if(stemDown)-gap*1.25f else gap*1.25f))}
                    p.style=Paint.Style.STROKE;p.strokeWidth=gap*.19f;c.drawPath(flag,p);p.style=Paint.Style.FILL
                }
            }
        }
        for(group in beamGroups){
            val seq=group.chords
            if(seq.last().at-first<start||seq.first().at-first>finish)continue
            val down=down(seq.first())
            for((a,b) in seq.zipWithNext()){
                p.color=noteColor(a.notes.first());p.strokeWidth=gap*.43f
                c.drawLine(stemX(a),stemY(a),stemX(b),stemY(b),p)
                for(level in 2..5){
                    val leftBeam=a.notes.any{it.beams[level] in listOf("begin","continue")}
                    val rightBeam=b.notes.any{it.beams[level] in listOf("continue","end")}
                    if(leftBeam&&rightBeam){
                        val offset=(level-1)*gap*.63f*(if(down)-1 else 1)
                        c.drawLine(stemX(a),stemY(a)+offset,stemX(b),stemY(b)+offset,p)
                    }
                }
            }
        }
        for(tie in ties){
            if(tie.b.start-first<start||tie.a.start-first>finish)continue
            val a=x(tie.a.start)+gap*.5f;val b=x(tie.b.start)-gap*.5f
            if(b<=a)continue
            val yy=y(tie.a)+gap*.65f;val yy2=y(tie.b)+gap*.65f
            val path=Path().apply{moveTo(a,yy);quadTo((a+b)/2,maxOf(yy,yy2)+gap*.95f,b,yy2)}
            p.color=noteColor(tie.a);p.style=Paint.Style.STROKE;p.strokeWidth=gap*.12f;c.drawPath(path,p);p.style=Paint.Style.FILL
        }
        val cursor=x(first+time)
        p.color=0x4436a1a8;c.drawRect(cursor-gap*.42f,0f,cursor+gap*.42f,h,p)
        p.color=teal;p.strokeWidth=gap*.16f;c.drawLine(cursor,0f,cursor,h,p)
        c.restore()
        // Fixed header reflects the current bar. Source key/meter are not
        // claimed for MIDI or pitch-adapted notation.
        val current=barAt(first+time)
        drawText(c,if(original)"MusicXML · исходные ноты" else "Учебная запись",gap*.65f,gap*1.15f,gap*.92f,gray)
        for(staff in activeStaff){
            val clef=clef(staff,first+time);val base=bottom(staff)
            val symbol=if(clef.sign=="G")"\uD834\uDD1E" else "\uD834\uDD22"
            if(p.hasGlyph(symbol))drawText(c,symbol,gap*.9f,base-gap*.6f,gap*4.2f)
            else drawText(c,clef.sign,gap*.9f,base-gap*1.3f,gap*2.1f)
            if(clef.octaveChange!=0)drawText(c,if(kotlin.math.abs(clef.octaveChange)==1)"8" else "15",gap*1.3f,if(clef.octaveChange>0)base-gap*4.3f else base+gap,gap*.85f)
            val key=if(original)current?.keys?.get(staff)?:0 else 0
            val keyPositions=if(clef.sign=="G"){
                if(key>=0)listOf(8,5,9,6,3,7,4) else listOf(4,7,3,6,2,5,1)
            }else{
                if(key>=0)listOf(6,3,7,4,1,5,2) else listOf(2,5,1,4,0,3,-1)
            }
            val keyCount=kotlin.math.abs(key).coerceAtMost(7)
            repeat(keyCount){i->drawText(c,if(key>0)"♯" else "♭",gap*(3.25f+i*.72f),base-keyPositions[i]*gap/2+gap*.4f,gap*1.5f)}
            val meter=if(original)current?.meter else null
            if(meter!=null){
                val parts=meter.split("/")
                if(parts.size==2){
                    val mx=gap*(3.65f+keyCount*.72f)
                    drawText(c,parts[0],mx,base-gap*2.1f,gap*1.45f)
                    drawText(c,parts[1],mx,base-gap*.5f,gap*1.45f)
                }
            }
        }
    }
}
