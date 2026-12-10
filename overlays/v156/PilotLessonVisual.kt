package ru.keyquest.app

import android.content.Context
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.RectF
import android.view.View

/** Small teaching diagrams for the first lesson, drawn at any screen density. */
class PilotLessonVisual(context:Context, private val step:Int, private val ink:Int,
    private val accent:Int,private val success:Int):View(context){
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    private val panel=0xff34465d.toInt()
    private val dark=0xff202834.toInt()
    private var done=0
    private var total=0
    private var pulse=-1
    fun update(completed:Int,count:Int,beat:Int=-1){
        done=completed;total=count;pulse=beat;invalidate()
    }
    private fun fill(color:Int){p.color=color;p.style=Paint.Style.FILL}
    private fun box(c:Canvas,x:Float,y:Float,w:Float,h:Float,color:Int,r:Float=5f){
        fill(color);c.drawRoundRect(RectF(x,y,x+w,y+h),r,r,p)
    }
    private fun label(c:Canvas,t:String,x:Float,y:Float,size:Float,color:Int=ink){
        fill(color);p.textSize=size;p.textAlign=Paint.Align.CENTER;c.drawText(t,x,y,p)
    }
    private fun line(c:Canvas,x:Float,y:Float,xx:Float,yy:Float,color:Int){
        fill(color);p.strokeWidth=2f;c.drawLine(x,y,xx,yy,p)
    }
    private fun dot(c:Canvas,x:Float,y:Float,r:Float,color:Int){
        fill(color);c.drawCircle(x,y,r,p)
    }
    private fun note(c:Canvas,x:Float,y:Float,hollow:Boolean,stem:Boolean=true){
        fill(accent)
        if(hollow){p.style=Paint.Style.STROKE;p.strokeWidth=2f}
        c.drawOval(RectF(x-7,y-4,x+7,y+4),p);p.style=Paint.Style.FILL
        if(stem)line(c,x+6,y,x+6,y-23,accent)
    }
    private fun keyboard(c:Canvas){
        val names=listOf("До","Ре","Ми","Фа","Соль","Ля","Си")
        for(i in 0..6){
            val color=if(i==0||step==1&&i<3)accent else 0xffeeeae1.toInt()
            box(c,12f+i*42,22f,40f,72f,color,3f)
            label(c,names[i],32f+i*42,84f,11f,dark)
        }
        for(i in listOf(0,1,3,4,5))box(c,40f+i*42,22f,24f,43f,dark,3f)
        if(step==0){
            label(c,"2 черные",74f,15f,11f);label(c,"3 черные",221f,15f,11f)
            line(c,32f,114f,32f,96f,accent);line(c,32f,96f,26f,104f,accent);line(c,32f,96f,38f,104f,accent)
            label(c,"← ниже",115f,122f,12f);label(c,"выше →",250f,122f,12f)
        }else for(i in 0..2){
            dot(c,32f+i*42,115f,11f,accent);label(c,(i+1).toString(),32f+i*42,119f,12f,dark)
        }
    }
    override fun onDraw(c:Canvas){
        super.onDraw(c)
        if(width<=0||height<=0)return
        val scale=minOf(width/320f,height/150f)
        c.save();c.translate((width-320*scale)/2,(height-150*scale)/2);c.scale(scale,scale)
        when(step){
            0,1->keyboard(c)
            2->{
                val words=listOf("Слушай","Напой","Повтори")
                val symbols=listOf("♪","♫","✓")
                for(i in 0..2){
                    val x=53f+i*107
                    dot(c,x,53f,29f,panel);label(c,symbols[i],x,64f,31f,accent)
                    label(c,words[i],x,100f,13f)
                    if(i<2)label(c,"→",x+53,60f,19f,accent)
                }
                label(c,"Не угадывай по картинке — слушай",160f,124f,12f)
            }
            3->{
                for(i in 0..3){
                    val x=44f+i*77
                    dot(c,x,52f,24f,if(pulse==i)accent else panel)
                    label(c,(i+1).toString(),x,60f,20f,if(pulse==i)dark else ink)
                    label(c,"До",x,97f,13f)
                }
                label(c,"Один удар — одно нажатие",160f,123f,13f,accent)
            }
            4->{
                note(c,67f,36f,false);note(c,230f,36f,true)
                label(c,"Четверть",67f,59f,13f);label(c,"Половинная",230f,59f,13f)
                box(c,29f,76f,76f,23f,accent);box(c,154f,76f,152f,23f,accent)
                line(c,230f,76f,230f,99f,dark)
                label(c,"1",67f,93f,13f,dark);label(c,"1",192f,93f,13f,dark);label(c,"2",268f,93f,13f,dark)
                label(c,"Держи, не нажимай снова",230f,121f,11f)
            }
            5->{
                val xs=listOf(30f,83f,136f,184f,237f,290f)
                val ys=listOf(79f,57f,35f,35f,57f,79f)
                val names=listOf("До","Ре","Ми","Ми","Ре","До")
                for(i in 0..5){
                    if(i<5&&i!=2)line(c,xs[i],ys[i],xs[i+1],ys[i+1],accent)
                    dot(c,xs[i],ys[i],7f,accent);label(c,names[i],xs[i],ys[i]+22,11f)
                }
                line(c,160f,18f,160f,105f,ink)
                label(c,"Вверх",82f,123f,13f);label(c,"Вниз",238f,123f,13f)
            }
            6->{
                note(c,39f,34f,false);note(c,88f,34f,false);note(c,218f,34f,true,false)
                label(c,"Ре",39f,58f,12f);label(c,"Ре",88f,58f,12f);label(c,"До",218f,58f,12f)
                box(c,15f,75f,45f,18f,accent);box(c,64f,75f,45f,18f,accent)
                box(c,118f,75f,184f,18f,accent)
                for(i in 1..3)line(c,118f+i*46,75f,118f+i*46,93f,dark)
                label(c,"2 нажатия",62f,118f,12f);label(c,"4 доли",210f,118f,12f)
            }
            else->{
                for(i in 0..3){
                    val x=12f+i*78
                    box(c,x,23f,68f,70f,panel,8f)
                    label(c,(i+1).toString(),x+34,58f,23f,accent);label(c,"такт",x+34,80f,11f)
                }
                label(c,"Сыграй от начала до конца",160f,122f,13f)
            }
        }
        if(total>0){
            val n=total.coerceAtMost(16)
            for(i in 0 until n){
                val w=280f/n
                box(c,20f+i*w,139f,w-3f,5f,if(i<done)success else panel,2f)
            }
        }
        c.restore()
    }
}
