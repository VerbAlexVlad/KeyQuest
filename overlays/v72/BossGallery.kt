package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.view.View
import ru.keyquest.core.Challenge
import kotlin.math.*

/** Display aliases are cosmetic. The Challenge enum remains the source of rules and rewards. */
object BossGallery {
    data class Identity(val name:String,val world:Int,val tier:Int,val greeting:String)
    private val names=listOf(
        listOf("Каменный Ключ","Страж первых звуков","Хранитель врат"),
        listOf("Чернильный Дух","Смотритель свитков","Архивариус"),
        listOf("Песочный Такт","Часовой пульса","Владыка времени"),
        listOf("Страж левого моста","Страж правого моста","Хранитель дуэта"),
        listOf("Лесной Интервал","Садовник ступеней","Владыка гамм"),
        listOf("Кристальный Терц","Страж созвучий","Король гармонии"),
        listOf("Тихий Шёпот","Хранитель отражений","Владыка эха"),
        listOf("Искра фразы","Страж динамики","Королева выразительности"),
        listOf("Медный Механизм","Страж клавиатуры","Мастер инструмента"),
        listOf("Смотритель строк","Рыцарь партитуры","Хранитель нотного пути"),
        listOf("Искатель мотивов","Страж вариаций","Маг мелодий"),
        listOf("Распорядитель сцены","Хранитель занавеса","Великий Дирижёр")
    )
    private val introductions=listOf(
        "Покажи, как уверенно ты освоил основы.",
        "Прочитай музыкальные знаки и вспомни изученные правила.",
        "Сохрани пульс и внимательно считай длительности.",
        "Вспомни обе партии и их связь.",
        "Узнай ступени, интервалы и их порядок.",
        "Сравни созвучия и применяй изученную гармонию.",
        "Слушай внимательно и сравнивай звучание.",
        "Вспомни, как передать характер музыкальной мысли.",
        "Покажи знание функций инструмента.",
        "Смотри на ноты и соблюдай записанный ритм.",
        "Вспомни способы развития музыкальных идей.",
        "Собери освоенные навыки для концертного испытания."
    )
    fun identity(b:Challenge):Identity{
        val group=Challenge.values().filter{it.world==b.world}
        val tier=group.indexOf(b)
        require(tier in 0..2)
        return Identity(names[b.world-1][tier],b.world,tier+1,introductions[b.world-1])
    }
}
class BossPortrait(context:Context,val challenge:Challenge,val ready:Boolean,val won:Boolean):View(context){
    private val identity=BossGallery.identity(challenge)
    private val theme=WorldAtmosphere.forWorld(identity.world)
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    init{tag="boss-portrait-"+challenge.name;importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    private fun circle(c:Canvas,x:Float,y:Float,r:Float,color:Int){
        p.style=Paint.Style.FILL;p.color=color;c.drawCircle(x,y,r,p)
    }
    override fun onDraw(canvas:Canvas){
        super.onDraw(canvas)
        val s=min(width/120f,height/120f)
        if(s<=0)return
        canvas.save();canvas.translate((width-120*s)/2,(height-120*s)/2);canvas.scale(s,s)
        val accent=if(won)0xffa8d7a8.toInt() else theme.accent
        val dark=theme.bottom
        p.style=Paint.Style.FILL;p.shader=RadialGradient(60f,52f,60f,theme.top,dark,Shader.TileMode.CLAMP)
        canvas.drawCircle(60f,60f,57f,p);p.shader=null
        p.color=accent;p.style=Paint.Style.STROKE;p.strokeWidth=2f
        canvas.drawCircle(60f,60f,55f,p)
        for(i in 0 until identity.tier){
            val a=(i-(identity.tier-1)/2f)*.38
            circle(canvas,60f+(sin(a)*43).toFloat(),60f-(cos(a)*43).toFloat(),3f,accent)
        }
        // Three tiers have increasingly ornate crowns; worlds vary silhouette and motif.
        val shoulder=Path().apply{moveTo(13f,103f);lineTo(25f,80f);lineTo(43f,73f);lineTo(77f,73f);lineTo(95f,80f);lineTo(107f,103f);close()}
        p.style=Paint.Style.FILL;p.color=accent;canvas.drawPath(shoulder,p)
        p.color=theme.top;canvas.drawRoundRect(RectF(27f,82f,93f,106f),8f,8f,p)
        val mask=Path().apply{
            moveTo(35f,43f)
            when((identity.world-1)%4){
                0->{lineTo(31f,25f);lineTo(46f,35f);lineTo(60f,22f);lineTo(74f,35f);lineTo(89f,25f);lineTo(85f,43f)}
                1->{quadTo(60f,12f,85f,43f)}
                2->{lineTo(60f,25f);lineTo(85f,43f)}
                else->{lineTo(38f,30f);lineTo(82f,30f);lineTo(85f,43f)}
            }
            lineTo(81f,70f);lineTo(60f,87f);lineTo(39f,70f);close()
        }
        p.color=accent;canvas.drawPath(mask,p)
        p.color=dark;canvas.drawRoundRect(RectF(42f,47f,78f,68f),7f,7f,p)
        p.color=accent;canvas.drawLine(46f,54f,54f,57f,p);canvas.drawLine(66f,57f,74f,54f,p)
        circle(canvas,49f,56f,2f,accent);circle(canvas,71f,56f,2f,accent)
        p.color=dark;canvas.drawRect(57f,69f,63f,76f,p)
        p.typeface=Typeface.DEFAULT_BOLD;p.textAlign=Paint.Align.CENTER;p.textSize=16f;p.color=accent
        canvas.drawText(listOf("✦","♪","◷","Ⅱ","♮","♫","≈","✧","♯","≋","✺","★")[identity.world-1],60f,100f,p)
        if(identity.tier>1){
            for(x in listOf(25f,95f))circle(canvas,x,78f,if(identity.tier==3)6f else 4f,accent)
        }
        if(!ready&&!won){
            p.color=0x88071120.toInt();canvas.drawCircle(60f,60f,55f,p)
        }
        if(won||!ready){
            circle(canvas,101f,96f,13f,if(won)0xffb5dfb1.toInt() else 0xffc7b9a2.toInt())
            p.color=dark;p.textSize=16f;canvas.drawText(if(won)"✓" else "×",101f,102f,p)
        }
        canvas.restore()
    }
}
