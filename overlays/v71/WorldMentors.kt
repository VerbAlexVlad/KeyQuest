package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.view.View
import kotlin.math.min

object WorldMentors {
    data class Guide(val name:String,val role:String,val greeting:String,val motif:String,val kind:Int)
    private val guides=listOf(
        Guide("Маэстро","Хранитель академии","Начнём с простого. Найди удобное положение рук и прислушайся к звуку.","✦",0),
        Guide("Лира","Хранительница нот","Смотри на положение ноты, а затем найди её на клавиатуре.","♪",1),
        Guide("Тактик","Страж ритма","Сначала поймай ровный пульс. Скорость придёт позже.","◷",2),
        Guide("Дуэт","Мастер двух голосов","Разучи каждую партию отдельно, затем соедини их.","Ⅱ",0),
        Guide("Флора","Хранительница гамм","Замечай порядок ступеней и расстояния между ними.","♮",1),
        Guide("Аккорд","Мастер гармонии","Прислушайся к тому, как звуки соединяются в созвучия.","♫",2),
        Guide("Эхо","Хранитель слуха","Сначала слушай, затем сравнивай. Не торопись угадывать.","≈",3),
        Guide("Аврора","Мастер выразительности","Поищи характер фразы, сохраняя её ритм.","✧",1),
        Guide("Механик","Хранитель инструмента","Разберём управление инструментом шаг за шагом.","♯",2),
        Guide("Скриптор","Проводник по нотам","Посмотри на размер, ключ и движение мелодии до начала игры.","≋",3),
        Guide("Искра","Хранительница мелодий","Попробуй создать свой вариант. Сохрани идею и сравни звучание.","✺",0),
        Guide("Дирижёр","Наставник концертного зала","Подготовь партии и сыграй в удобном темпе, сохраняя пульс.","★",3)
    )
    fun guide(world:Int):Guide=guides[world-1]
}
class MentorPortrait(context:Context,val world:Int,initialMood:Int=0):View(context){
    private val guide=WorldMentors.guide(world)
    private val theme=WorldAtmosphere.forWorld(world)
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    var mood=initialMood.coerceIn(0,2)
        private set
    init{tag="mentor-portrait-"+world;importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    fun express(value:Int){mood=value.coerceIn(0,2);invalidate()}
    private fun fill(c:Canvas,x:Float,y:Float,r:Float,color:Int){
        p.style=Paint.Style.FILL;p.color=color;c.drawCircle(x,y,r,p)
    }
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        val scale=min(width,height)/100f
        if(scale<=0)return
        canvas.save();canvas.translate((width-100*scale)/2,(height-100*scale)/2);canvas.scale(scale,scale)
        val accent=theme.accent
        val dark=theme.bottom
        p.style=Paint.Style.FILL;p.shader=RadialGradient(50f,46f,52f,theme.top,dark,Shader.TileMode.CLAMP)
        canvas.drawCircle(50f,50f,47f,p);p.shader=null
        p.color=accent;p.style=Paint.Style.STROKE;p.strokeWidth=1.6f;canvas.drawCircle(50f,50f,46f,p)
        p.style=Paint.Style.FILL;p.color=accent
        canvas.drawRoundRect(RectF(20f,70f,80f,92f),13f,13f,p)
        p.color=dark;canvas.drawRoundRect(RectF(26f,74f,74f,91f),9f,9f,p)
        val skin=when(guide.kind){0->0xffe6c095.toInt();1->0xffd7c6ea.toInt();2->0xffd2b690.toInt();else->0xffb3d4d7.toInt()}
        p.color=skin
        when(guide.kind){
            0->{val ears=Path().apply{moveTo(25f,40f);lineTo(23f,15f);lineTo(43f,30f);lineTo(57f,30f);lineTo(77f,15f);lineTo(75f,40f);close()};canvas.drawPath(ears,p)}
            1->{val ears=Path().apply{moveTo(30f,46f);lineTo(12f,34f);lineTo(32f,58f);lineTo(68f,58f);lineTo(88f,34f);lineTo(70f,46f);close()};canvas.drawPath(ears,p)}
            2->{canvas.drawCircle(27f,35f,12f,p);canvas.drawCircle(73f,35f,12f,p)}
            else->{canvas.drawOval(RectF(21f,19f,41f,46f),p);canvas.drawOval(RectF(59f,19f,79f,46f),p)}
        }
        p.color=skin;canvas.drawOval(RectF(25f,29f,75f,77f),p)
        p.color=dark;canvas.drawRoundRect(RectF(30f,25f,70f,38f),6f,6f,p)
        if(mood==1){
            p.style=Paint.Style.STROKE;p.color=dark;p.strokeWidth=2.7f
            canvas.drawArc(RectF(34f,45f,46f,54f),195f,150f,false,p)
            canvas.drawArc(RectF(54f,45f,66f,54f),195f,150f,false,p)
        }else{
            fill(canvas,40f,49f,3.8f,dark);fill(canvas,60f,49f,3.8f,dark)
            fill(canvas,41f,48f,1.1f,Color.WHITE);fill(canvas,61f,48f,1.1f,Color.WHITE)
        }
        p.color=dark;p.style=Paint.Style.STROKE;p.strokeWidth=2f
        if(mood==2){canvas.drawLine(45f,64f,55f,64f,p)}
        else canvas.drawArc(RectF(42f,57f,58f,68f),15f,150f,false,p)
        p.style=Paint.Style.FILL;fill(canvas,50f,81f,8f,accent)
        p.color=dark;p.typeface=Typeface.DEFAULT_BOLD;p.textSize=13f;p.textAlign=Paint.Align.CENTER
        canvas.drawText(guide.motif,50f,85f,p)
        if(mood!=0){
            fill(canvas,83f,22f,12f,if(mood==1)0xffa7ddae.toInt() else 0xffe6c585.toInt())
            p.color=dark;p.textSize=14f;canvas.drawText(if(mood==1)"✓" else "?",83f,27f,p)
        }
        canvas.restore()
    }
}
