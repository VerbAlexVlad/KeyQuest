package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.view.View
import ru.keyquest.core.Challenge
import kotlin.math.*

/** Scalable, local artwork. No bitmap decoding or network calls during scrolling. */
internal class RoyalNavIcon(context:Context,private val kind:Int,private val tint:Int,private val active:Boolean):View(context){
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    override fun onDraw(c:Canvas){
        val s=min(width,height)/48f
        if(s<=0f)return
        c.save();c.translate((width-48*s)/2,(height-48*s)/2);c.scale(s,s)
        p.color=if(active)0x283fd5ff else 0x00000000
        c.drawRoundRect(4f,4f,44f,44f,11f,11f,p)
        p.color=tint;p.strokeWidth=2.2f;p.style=Paint.Style.STROKE;p.strokeCap=Paint.Cap.ROUND;p.strokeJoin=Paint.Join.ROUND
        when(kind){
            0->{
                c.drawPath(Path().apply{moveTo(10f,23f);lineTo(24f,10f);lineTo(38f,23f);moveTo(14f,21f);lineTo(14f,37f);lineTo(34f,37f);lineTo(34f,21f);moveTo(21f,37f);lineTo(21f,28f);lineTo(27f,28f);lineTo(27f,37f)},p)
            }
            1->{
                c.drawRoundRect(8f,13f,40f,35f,3f,3f,p)
                for(i in 1..4)c.drawLine(8f+i*6.4f,13f,8f+i*6.4f,35f,p)
                p.style=Paint.Style.FILL
                for(i in listOf(1,2,4))c.drawRoundRect(8f+i*6.4f-2f,13f,8f+i*6.4f+2f,26f,1f,1f,p)
            }
            else->{
                c.drawCircle(24f,16f,7f,p)
                c.drawPath(Path().apply{moveTo(11f,37f);cubicTo(11f,22f,37f,22f,37f,37f);close()},p)
            }
        }
        p.style=Paint.Style.FILL
        if(active)c.drawRoundRect(17f,43f,31f,45f,1f,1f,p)
        c.restore()
    }
}
internal class RoyalHintIcon(context:Context,private val completed:Boolean):View(context){
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    init{importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    override fun onDraw(c:Canvas){
        val s=min(width,height)/64f;if(s<=0)return
        c.save();c.translate((width-64*s)/2,(height-64*s)/2);c.scale(s,s)
        p.shader=RadialGradient(32f,32f,30f,0x405bd4ff,0x0038baff,Shader.TileMode.CLAMP)
        c.drawCircle(32f,32f,30f,p);p.shader=null
        p.color=QuestDesign.activeGold;p.style=Paint.Style.STROKE;p.strokeWidth=2f
        c.drawCircle(32f,32f,28f,p)
        if(completed){p.strokeWidth=4f;c.drawPath(Path().apply{moveTo(18f,32f);lineTo(28f,42f);lineTo(46f,23f)},p)}
        else{
            p.strokeWidth=3f;c.drawRoundRect(23f,15f,41f,36f,9f,9f,p)
            p.style=Paint.Style.FILL;c.drawRoundRect(18f,28f,46f,47f,4f,4f,p)
            p.color=QuestDesign.background;c.drawCircle(32f,35f,3f,p);c.drawRect(30.5f,35f,33.5f,42f,p)
        }
        p.style=Paint.Style.FILL;c.restore()
    }
}
private object RoyalMotifs{
    // One architectural vocabulary per world; ten silhouettes per vocabulary.
    val glyphs=listOf("♪","♫","♩","♬","♯","♭","♮","Ⅱ","Ⅲ","✦")
    val bossMarks=listOf(
        listOf("⚿","♪","♜"),listOf("✒","≋","▤"),listOf("⌛","◷","♛"),
        listOf("↙","↘","Ⅱ"),listOf("↕","♮","✿"),listOf("Ⅲ","◇","♛"),
        listOf("≈","◐","≋"),listOf("✧","↗","♕"),listOf("⚙","♯","⚒"),
        listOf("≡","♜","♬"),listOf("♪","↻","✵"),listOf("✦","▥","♛")
    )
    fun shape(kind:Int,l:Float,t:Float,r:Float,b:Float):Path{
        val x=(l+r)/2;val w=r-l;val h=b-t
        return Path().apply{
            moveTo(l,b);lineTo(l,t+h*.45f)
            when(kind){
                0->cubicTo(l,t,x-w*.28f,t,x,t)
                1->{lineTo(l+w*.12f,t+h*.25f);lineTo(x,t)}
                2->{lineTo(l,t+h*.15f);lineTo(l+w*.19f,t+h*.15f);lineTo(l+w*.19f,t);lineTo(x,t)}
                3->quadTo(l+w*.12f,t+h*.06f,x,t)
                4->{lineTo(l+w*.15f,t+h*.08f);lineTo(x,t+h*.08f)}
                5->{lineTo(l+w*.08f,t+h*.22f);quadTo(x-w*.25f,t+h*.04f,x,t)}
                6->{lineTo(l+w*.17f,t+h*.30f);lineTo(l+w*.17f,t+h*.12f);lineTo(x,t)}
                7->{lineTo(l+w*.05f,t+h*.12f);lineTo(x,t+h*.18f)}
                8->{quadTo(l-w*.06f,t+h*.12f,l+w*.24f,t+h*.11f);lineTo(x,t)}
                else->{lineTo(l,t+h*.15f);lineTo(l+w*.17f,t+h*.15f);lineTo(l+w*.17f,t);lineTo(x,t+h*.07f)}
            }
            when(kind){
                0->cubicTo(x+w*.28f,t,r,t,r,t+h*.45f)
                1->{lineTo(r-w*.12f,t+h*.25f);lineTo(r,t+h*.45f)}
                2->{lineTo(r-w*.19f,t);lineTo(r-w*.19f,t+h*.15f);lineTo(r,t+h*.15f)}
                3->quadTo(r-w*.12f,t+h*.06f,r,t+h*.45f)
                4->{lineTo(r-w*.15f,t+h*.08f);lineTo(r,t+h*.45f)}
                5->{quadTo(x+w*.25f,t+h*.04f,r-w*.08f,t+h*.22f);lineTo(r,t+h*.45f)}
                6->{lineTo(r-w*.17f,t+h*.12f);lineTo(r-w*.17f,t+h*.30f);lineTo(r,t+h*.45f)}
                7->{lineTo(r-w*.05f,t+h*.12f);lineTo(r,t+h*.45f)}
                8->{lineTo(r-w*.24f,t+h*.11f);quadTo(r+w*.06f,t+h*.12f,r,t+h*.45f)}
                else->{lineTo(r-w*.17f,t);lineTo(r-w*.17f,t+h*.15f);lineTo(r,t+h*.15f)}
            }
            lineTo(r,b);close()
        }
    }
    fun star(x:Float,y:Float,r:Float,n:Int=4):Path=Path().apply{
        for(i in 0 until n*2){
            val a=-PI/2+i*PI/n;val radius=if(i%2==0)r else r*.39f
            val px=x+(cos(a)*radius).toFloat();val py=y+(sin(a)*radius).toFloat()
            if(i==0)moveTo(px,py) else lineTo(px,py)
        };close()
    }
}
internal class RoyalArch(context:Context,val number:Int,private val world:Int,private val open:Boolean,
    private val done:Boolean,private val focus:Boolean):View(context){
    val designId="arch-"+world+"-"+((number-1)%10+1)
    private val kind=(number-1)%10
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    init{require(number in 1..120&&world in 1..12);tag=designId;importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    override fun onDraw(c:Canvas){
        val s=min(width/140f,height/112f);if(s<=0)return
        c.save();c.translate((width-140*s)/2,(height-112*s)/2);c.scale(s,s)
        val accent=RibbonStyle.accent(world)
        val trim=if(focus)QuestDesign.activeGold else accent
        val stone=if(open)0xff4a5368.toInt() else 0xff30384b.toInt()
        val dark=0xff121a2d.toInt()
        if(focus){
            p.shader=RadialGradient(70f,60f,68f,0x99ffc65b.toInt(),0x00ffc65b,Shader.TileMode.CLAMP)
            c.drawRect(0f,0f,140f,112f,p);p.shader=null
        }
        val outer=RoyalMotifs.shape(kind,15f,12f,125f,103f)
        p.shader=LinearGradient(0f,12f,0f,106f,stone,dark,Shader.TileMode.CLAMP)
        c.drawPath(outer,p);p.shader=null;p.style=Paint.Style.STROKE;p.strokeWidth=2.2f;p.color=trim;c.drawPath(outer,p)
        val inner=RoyalMotifs.shape(kind,30f,24f,110f,100f)
        p.style=Paint.Style.FILL;p.shader=LinearGradient(30f,20f,110f,103f,if(open)0xff202b49.toInt() else dark,0xff0a1020.toInt(),Shader.TileMode.CLAMP)
        c.drawPath(inner,p);p.shader=null
        p.color=trim;p.alpha=if(open)220 else 125;p.style=Paint.Style.STROKE;p.strokeWidth=1.3f;c.drawPath(inner,p)
        p.style=Paint.Style.FILL
        for(x in listOf(16f,113f)){
            p.color=stone;c.drawRoundRect(x,50f,x+11f,101f,2f,2f,p)
            p.color=trim;p.alpha=if(open)220 else 125
            for(i in 0..(kind%4))c.drawLine(x+1f,61f+i*9f,x+10f,61f+i*9f,p)
            p.color=trim;c.drawRoundRect(x-2f,98f,x+13f,104f,2f,2f,p)
        }
        p.color=trim;p.alpha=if(open)255 else 145
        c.drawPath(RoyalMotifs.star(70f,30f,8f,if(kind%2==0)4 else 6),p)
        p.typeface=Typeface.create("serif",Typeface.BOLD);p.textAlign=Paint.Align.CENTER;p.textSize=30f
        c.drawText(RoyalMotifs.glyphs[kind],70f,70f,p)
        if(!open){
            p.style=Paint.Style.STROKE;p.strokeWidth=2f;c.drawRoundRect(64f,73f,76f,86f,6f,6f,p)
            p.style=Paint.Style.FILL;c.drawRoundRect(60f,81f,80f,94f,3f,3f,p)
            p.color=dark;c.drawCircle(70f,86f,2f,p)
        }else if(done){
            p.color=0xff85d84c.toInt();c.drawCircle(70f,88f,8f,p)
            p.color=dark;p.textSize=12f;c.drawText("✓",70f,92f,p)
        }
        p.alpha=255;p.color=0xff182338.toInt();c.drawRoundRect(49f,2f,91f,21f,6f,6f,p)
        p.color=trim;p.style=Paint.Style.STROKE;p.strokeWidth=1.2f;c.drawRoundRect(49f,2f,91f,21f,6f,6f,p)
        p.style=Paint.Style.FILL;p.color=QuestDesign.ink;p.textSize=14f;p.typeface=Typeface.DEFAULT_BOLD;c.drawText(number.toString(),70f,16f,p)
        p.color=trim;p.alpha=190;c.drawRoundRect(9f,103f,131f,108f,2f,2f,p);p.alpha=255
        c.restore()
    }
}
internal class RoyalBossSeal(context:Context,val challenge:Challenge,private val ready:Boolean,
    private val won:Boolean,private val focus:Boolean):View(context){
    private val identity=BossGallery.identity(challenge)
    val designId="seal-"+identity.world+"-"+identity.tier
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    init{tag=designId;importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    private fun line(c:Canvas,x:Float,y:Float,a:Float,b:Float){c.drawLine(x,y,a,b,p)}
    private fun mark(c:Canvas,w:Int,t:Int){
        p.style=Paint.Style.STROKE;p.strokeWidth=3f;p.strokeJoin=Paint.Join.ROUND;p.strokeCap=Paint.Cap.ROUND
        when(w){
            1->when(t){
                1->{c.drawCircle(49f,52f,10f,p);line(c,57f,59f,81f,81f);line(c,73f,73f,79f,65f);line(c,79f,79f,86f,72f)}
                2->{c.drawOval(42f,67f,57f,78f,p);line(c,57f,73f,57f,40f);c.drawPath(Path().apply{moveTo(57f,40f);quadTo(79f,41f,80f,57f);quadTo(68f,48f,57f,49f)},p)}
                else->{c.drawPath(RoyalMotifs.shape(1,41f,40f,79f,81f),p);line(c,60f,52f,60f,81f)}
            }
            2->when(t){
                1->{c.drawPath(Path().apply{moveTo(44f,81f);quadTo(38f,49f,83f,39f);quadTo(80f,73f,44f,81f);lineTo(71f,51f)},p)}
                2->{c.drawRoundRect(40f,43f,80f,80f,5f,5f,p);for(y in 52..72 step 10)line(c,47f,y.toFloat(),73f,y.toFloat())}
                else->{c.drawPath(Path().apply{moveTo(60f,48f);quadTo(49f,38f,35f,45f);lineTo(35f,75f);quadTo(49f,70f,60f,81f);quadTo(71f,70f,85f,75f);lineTo(85f,45f);quadTo(71f,38f,60f,48f);lineTo(60f,81f)},p)}
            }
            3->if(t==1){c.drawPath(Path().apply{moveTo(43f,39f);lineTo(77f,39f);lineTo(77f,44f);lineTo(60f,60f);lineTo(77f,76f);lineTo(77f,82f);lineTo(43f,82f);lineTo(43f,76f);lineTo(60f,60f);lineTo(43f,44f);close()},p)}
                else{c.drawCircle(60f,60f,21f,p);line(c,60f,60f,60f,46f);line(c,60f,60f,if(t==2)73f else 45f,66f);if(t==3)for(i in 0..7){val a=i*PI/4;line(c,60f+(cos(a)*25).toFloat(),60f+(sin(a)*25).toFloat(),60f+(cos(a)*30).toFloat(),60f+(sin(a)*30).toFloat())}}
            4->{val x=if(t==1)45f else if(t==2)75f else 60f;c.drawPath(Path().apply{moveTo(34f,73f);lineTo(45f,49f);lineTo(75f,49f);lineTo(86f,73f);moveTo(35f,73f);lineTo(85f,73f)},p);line(c,x,49f,x,73f);if(t==3){line(c,48f,49f,48f,73f);line(c,72f,49f,72f,73f)}}
            5->{c.drawPath(Path().apply{moveTo(60f,84f);quadTo(34f,65f,42f,43f);quadTo(60f,45f,60f,72f);quadTo(60f,40f,80f,39f);quadTo(89f,64f,60f,84f)},p);if(t>1){line(c,60f,83f,60f,45f);if(t==3)c.drawCircle(60f,60f,27f,p)}}
            6->{for(i in 0 until t+1){val x=60f+(i-t/2f)*15f;c.drawPath(Path().apply{moveTo(x,39f+(i%2)*9);lineTo(x+10f,60f);lineTo(x,81f-(i%2)*9);lineTo(x-10f,60f);close()},p)}}
            7->{for(i in 0 until t+1){val r=6f+i*8;c.drawArc(60f-r,60f-r,60f+r,60f+r,-65f,130f,false,p);c.drawArc(60f-r,60f-r,60f+r,60f+r,115f,130f,false,p)}}
            8->{c.drawPath(RoyalMotifs.star(60f,60f,23f,if(t==1)4 else if(t==2)5 else 8),p);if(t>1)c.drawCircle(60f,60f,9f,p)}
            9->if(t==2){c.drawRoundRect(36f,44f,84f,77f,4f,4f,p);for(i in 1..5)line(c,36f+i*8,44f,36f+i*8,77f);p.style=Paint.Style.FILL;for(i in listOf(1,2,4,5))c.drawRect(34f+i*8,44f,38f+i*8,63f,p)}
                else{c.drawCircle(60f,60f,19f,p);c.drawCircle(60f,60f,7f,p);for(i in 0 until if(t==1)8 else 12){val a=i*2*PI/(if(t==1)8 else 12);line(c,60f+(cos(a)*18).toFloat(),60f+(sin(a)*18).toFloat(),60f+(cos(a)*25).toFloat(),60f+(sin(a)*25).toFloat())}}
            10->{for(i in 0..4)line(c,35f,44f+i*8,85f,44f+i*8);for(i in 0 until t){val x=44f+i*12;c.drawOval(x,65f-i*8,x+9f,71f-i*8,p);line(c,x+9f,67f-i*8,x+9f,45f-i*5)}}
            11->{for(i in 0 until t+1){val x=42f+i*12;c.drawOval(x,66f-i*5,x+9f,74f-i*5,p);line(c,x+9f,70f-i*5,x+9f,44f-i*3)};if(t>1)c.drawArc(35f,35f,85f,85f,200f,110f,false,p)}
            else->when(t){
                1->{c.drawPath(RoyalMotifs.star(60f,60f,25f,5),p)}
                2->{c.drawPath(Path().apply{moveTo(37f,40f);lineTo(83f,40f);lineTo(83f,82f);quadTo(69f,71f,60f,47f);quadTo(51f,71f,37f,82f);close()},p)}
                else->{line(c,43f,80f,78f,40f);c.drawPath(Path().apply{moveTo(37f,57f);quadTo(60f,34f,83f,57f)},p);c.drawPath(Path().apply{moveTo(39f,70f);quadTo(60f,87f,81f,70f)},p)}
            }
        }
        p.style=Paint.Style.FILL
    }
    override fun onDraw(c:Canvas){
        val s=min(width,height)/120f;if(s<=0)return
        c.save();c.translate((width-120*s)/2,(height-120*s)/2);c.scale(s,s)
        val t=identity.tier;val accent=if(focus||t==3)QuestDesign.activeGold else RibbonStyle.accent(identity.world)
        val dark=0xff121a2f.toInt()
        p.shader=RadialGradient(60f,54f,58f,if(focus)0x99ffc65b.toInt() else 0x404c638b,0x004c638b,Shader.TileMode.CLAMP)
        c.drawCircle(60f,60f,58f,p);p.shader=null
        val shield=Path().apply{moveTo(60f,9f);lineTo(98f,24f);lineTo(100f,69f);quadTo(94f,95f,60f,111f);quadTo(26f,95f,20f,69f);lineTo(22f,24f);close()}
        p.shader=LinearGradient(20f,15f,100f,105f,0xff4b536b.toInt(),dark,Shader.TileMode.CLAMP);c.drawPath(shield,p);p.shader=null
        p.style=Paint.Style.STROKE;p.strokeWidth=if(t==3)3f else 2f;p.color=accent;c.drawPath(shield,p)
        p.strokeWidth=1f;c.drawCircle(60f,60f,32f,p)
        p.style=Paint.Style.FILL
        for(i in 0 until t){p.color=accent;c.drawPath(RoyalMotifs.star(60f+(i-(t-1)/2f)*12f,21f,5f),p)}
        p.color=accent;p.alpha=if(ready||won)255 else 155
        mark(c,identity.world,t);p.alpha=255
        if(t==3){p.color=accent;for(x in listOf(19f,101f))c.drawPath(RoyalMotifs.star(x,60f,8f,4),p)}
        p.color=if(won)QuestDesign.play else if(ready)QuestDesign.activeGold else 0xff9baac3.toInt()
        c.drawCircle(60f,95f,8f,p);p.color=dark;p.textSize=12f;p.textAlign=Paint.Align.CENTER;p.typeface=Typeface.DEFAULT_BOLD
        c.drawText(if(won)"✓" else if(ready)"▶" else "×",60f,99f,p)
        c.restore()
    }
}
