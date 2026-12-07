package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.graphics.drawable.Drawable
import android.view.View
import kotlin.math.*
import kotlin.random.Random

/** Procedural illustration assets: fixed seed, original offline art, no network or raster dependencies. */
private object HallColors {
    val navy=0xff121e32.toInt()
    val gold=0xffe6b95e.toInt()
    val pale=0xffffe6ac.toInt()
    val stone=0xff4a566f.toInt()
    val burgundy=0xff773f43.toInt()
    val moss=0xff71894c.toInt()
    fun blend(a:Int,b:Int,t:Float)=CastleSkin.mix(a,b,t.coerceIn(0f,1f))
}
private class Painter(val canvas:Canvas){
    private val p=Paint(Paint.ANTI_ALIAS_FLAG)
    fun rounded(x:Float,y:Float,w:Float,h:Float,r:Float,a:Int,b:Int=a){
        p.style=Paint.Style.FILL;p.shader=if(a!=b)LinearGradient(x,y,x+w*.25f,y+h,a,b,Shader.TileMode.CLAMP)else null;p.color=if(a==b)a else Color.WHITE
        canvas.drawRoundRect(x,y,x+w,y+h,r,r,p);p.shader=null
    }
    fun ellipse(x:Float,y:Float,rx:Float,ry:Float,a:Int,b:Int=a){
        p.style=Paint.Style.FILL;p.shader=if(a!=b)LinearGradient(x-rx,y-ry,x+rx,y+ry,a,b,Shader.TileMode.CLAMP)else null;p.color=if(a==b)a else Color.WHITE
        canvas.drawOval(x-rx,y-ry,x+rx,y+ry,p);p.shader=null
    }
    fun stroke(x:Float,y:Float,x2:Float,y2:Float,color:Int,width:Float=1f){
        p.shader=null;p.color=color;p.style=Paint.Style.STROKE;p.strokeWidth=width;p.strokeCap=Paint.Cap.ROUND;canvas.drawLine(x,y,x2,y2,p);p.style=Paint.Style.FILL
    }
    fun shape(path:Path,a:Int,b:Int=a,top:Float=0f,bottom:Float=200f){
        p.style=Paint.Style.FILL;p.shader=if(a!=b)LinearGradient(0f,top,0f,max(top+1,bottom),a,b,Shader.TileMode.CLAMP)else null;p.color=if(a==b)a else Color.WHITE;canvas.drawPath(path,p);p.shader=null
    }
    fun outline(path:Path,color:Int,width:Float=1f){
        p.shader=null;p.style=Paint.Style.STROKE;p.strokeJoin=Paint.Join.ROUND;p.strokeWidth=width;p.color=color;canvas.drawPath(path,p);p.style=Paint.Style.FILL
    }
    fun light(x:Float,y:Float,r:Float,color:Int=0xffffc36c.toInt()){
        p.style=Paint.Style.FILL;p.shader=RadialGradient(x,y,r,intArrayOf((color and 0xffffff) or 0x66000000,(color and 0xffffff) or 0x22000000,color and 0xffffff),floatArrayOf(0f,.45f,1f),Shader.TileMode.CLAMP);p.color=Color.WHITE;canvas.drawCircle(x,y,r,p);p.shader=null
    }
    fun text(value:String,x:Float,y:Float,size:Float,color:Int=HallColors.pale){
        p.shader=null;p.style=Paint.Style.FILL;p.color=color;p.typeface=Typeface.create("sans-serif",Typeface.BOLD);p.textAlign=Paint.Align.CENTER;p.textSize=size;canvas.drawText(value,x,y,p)
    }
    fun polygon(vararg points:Float)=Path().apply{moveTo(points[0],points[1]);for(i in 2 until points.size step 2)lineTo(points[i],points[i+1]);close()}
    fun star(x:Float,y:Float,r:Float,earned:Boolean){
        val q=Path();for(i in 0..9){val a=-PI/2+i*PI/5;val d=if(i%2==0)r else r*.46f;val X=x+cos(a).toFloat()*d;val Y=y+sin(a).toFloat()*d;if(i==0)q.moveTo(X,Y)else q.lineTo(X,Y)};q.close()
        shape(q,if(earned)HallColors.pale else 0xff1a2537.toInt(),if(earned)0xffb47726.toInt() else 0xff29384a.toInt(),y-r,y+r);outline(q,if(earned)HallColors.gold else 0xff8590a0.toInt(),1f)
    }
    fun stone(x:Float,y:Float,w:Float,h:Float,seed:Int,lit:Boolean=false){
        val rand=Random(seed);val a=HallColors.blend(if(lit)0xff93714c.toInt()else HallColors.stone,Color.WHITE,rand.nextFloat()*.16f)
        val q=polygon(x+3,y,x+w-5,y+rand.nextFloat()*2,x+w,y+5,x+w-2,y+h-3,x+4,y+h,x,y+h-5,x,y+4)
        shape(q,a,HallColors.blend(a,Color.BLACK,.36f),y,y+h);outline(q,0xff152136.toInt(),1.1f)
        stroke(x+5,y+3,x+w-6,y+3,HallColors.blend(a,HallColors.pale,.34f),1.2f)
        for(i in 0..3){val xx=x+5+rand.nextFloat()*(w-10).coerceAtLeast(1f);val yy=y+5+rand.nextFloat()*(h-9).coerceAtLeast(1f);stroke(xx,yy,xx+rand.nextFloat()*3,yy+.5f,0x44333b4c,.65f)}
        if(seed%7==0){val xx=x+w*.6f;stroke(xx,y+2,xx-3,y+h*.42f,0x6643515d,1f);stroke(xx-3,y+h*.42f,xx+1,y+h*.66f,0x6643515d,1f)}
    }
    fun leaves(x:Float,y:Float,flip:Boolean,seed:Int){
        val rand=Random(seed);val dir=if(flip)-1f else 1f
        val vine=Path().apply{moveTo(x,y);cubicTo(x+dir*22,y+20,x-dir*12,y+46,x+dir*13,y+78)}
        outline(vine,0xff4d603e.toInt(),2f)
        for(i in 0..8){val yy=y+i*8.6f;val xx=x+dir*(sin(i*.67).toFloat()*9+4);val side=if(i%2==0)dir else -dir;val len=9+rand.nextFloat()*9
            val leaf=Path().apply{moveTo(xx,yy);quadTo(xx+side*len*.6f,yy-9,xx+side*len,yy+1);quadTo(xx+side*len*.7f,yy+10,xx,yy);close()}
            shape(leaf,HallColors.blend(HallColors.moss,HallColors.pale,.18f+rand.nextFloat()*.18f),0xff3c5a36.toInt(),yy-7,yy+8);stroke(xx,yy,xx+side*len*.8f,yy+1,0x668d9f5a,.8f)
        }
    }
    fun banner(x:Float,y:Float,w:Float,h:Float,note:Boolean=true){
        stroke(x-7,y,x+w+7,y,0xffb18449.toInt(),4f)
        val q=polygon(x,y+3,x+w,y+3,x+w,y+h*.79f,x+w*.5f,y+h,x,y+h*.79f)
        shape(q,0xff95524f.toInt(),0xff4f2739.toInt(),y,y+h);outline(q,HallColors.gold,1.8f)
        if(note){ellipse(x+w*.43f,y+h*.59f,5f,3.8f,HallColors.gold);stroke(x+w*.56f,y+h*.56f,x+w*.56f,y+h*.25f,HallColors.gold,2.4f);stroke(x+w*.56f,y+h*.25f,x+w*.76f,y+h*.33f,HallColors.gold,2.4f)}
        else for(i in 0..3)rounded(x+w*.18f+i*w*.17f,y+h*.28f,w*.13f,h*.31f,1f,HallColors.gold)
    }
    fun lantern(x:Float,y:Float,s:Float=1f){
        light(x,y+8*s,42*s)
        val c=canvas;c.save();c.translate(x,y);c.scale(s,s)
        stroke(0f,-18f,0f,-10f,0xff946b42.toInt(),2.5f)
        shape(polygon(-12f,-7f,0f,-17f,12f,-7f),0xffb98a4f.toInt(),0xff513b30.toInt(),-17f,-7f)
        rounded(-9f,-7f,18f,22f,3f,0xffffe6ac.toInt(),0xffd8903c.toInt())
        for(dx in listOf(-9f,0f,9f))stroke(dx,-7f,dx,15f,0xff62482d.toInt(),2f)
        rounded(-11f,14f,22f,4f,1f,0xffc89550.toInt(),0xff62482d.toInt());ellipse(0f,1f,3f,7f,0xfffff6ca.toInt(),0xffffac41.toInt());c.restore()
    }
    fun keyboard(x:Float,y:Float,w:Float,h:Float,count:Int=7){
        rounded(x-2,y-3,w+4,h+6,3f,0xff657184.toInt(),0xff151b27.toInt())
        val k=w/count
        for(i in 0 until count){rounded(x+i*k+.4f,y+h*.24f,k-.8f,h*.76f,1f,0xfff8edd3.toInt(),0xffb5ada4.toInt());if(i<count-1&&i%7 in listOf(0,1,3,4,5))rounded(x+(i+1)*k-k*.28f,y+h*.24f,k*.56f,h*.46f,1f,0xff536075.toInt(),0xff101724.toInt())}
        rounded(x+w*.42f,y+2,w*.16f,h*.13f,1f,0xffacc2aa.toInt())
    }
    fun chest(x:Float,y:Float,w:Float,h:Float){
        val lid=Path().apply{moveTo(x,y+h*.37f);quadTo(x,y,x+w*.5f,y);quadTo(x+w,y,x+w,y+h*.37f);close()}
        rounded(x,y+h*.30f,w,h*.70f,5f,0xffbf7934.toInt(),0xff55301d.toInt());shape(lid,0xffe0b66b.toInt(),0xff965521.toInt(),y,y+h*.4f);outline(lid,0xff6a442a.toInt(),1.3f)
        for(dx in listOf(w*.16f,w*.76f)){rounded(x+dx,y+h*.05f,w*.09f,h*.92f,2f,HallColors.pale,0xffb17b2f.toInt())}
        rounded(x,y+h*.36f,w,h*.07f,1f,HallColors.gold,0xff8d5827.toInt());rounded(x+w*.4f,y+h*.35f,w*.2f,h*.35f,3f,HallColors.pale,0xffae762d.toInt());ellipse(x+w*.5f,y+h*.5f,w*.025f,h*.045f,0xff473024.toInt())
    }
}

/** Fixed scenic layer. Text and actions remain native, independent of decorative pixels. */
class PaintedHall(private val lightTheme:Boolean,private val room:String):Drawable(){
    override fun draw(canvas:Canvas){
        val b=bounds;if(b.width()<=0||b.height()<=0)return
        canvas.save();canvas.translate(b.left.toFloat(),b.top.toFloat());canvas.scale(b.width()/360f,b.height()/760f)
        val a=Painter(canvas)
        if(lightTheme){a.rounded(0f,0f,360f,760f,0f,0xfffff8e9.toInt(),0xffe3d2b3.toInt());canvas.restore();return}
        val color=when(room){"world"->0xff2e3c56.toInt();"practiceTab"->0xff263c49.toInt();"profileTab"->0xff3c3048.toInt();else->0xff26374c.toInt()}
        a.rounded(0f,0f,360f,760f,0f,color,0xff080e1a.toInt())
        for(i in 0..2){val x=35f+i*108;val q=Path().apply{moveTo(x,608f);lineTo(x,241f);quadTo(x,160f,x+43,130f);quadTo(x+86,160f,x+86,241f);lineTo(x+86,608f);close()};a.shape(q,0xff162740.toInt(),0xff0c1525.toInt(),130f,608f);a.outline(q,0xff314056.toInt(),5f)}
        // Distant arched windows and moonlit silhouettes.
        for(i in 0..2){val x=57f+i*108;val q=Path().apply{moveTo(x,478f);lineTo(x,380f);quadTo(x,351f,x+21,333f);quadTo(x+42,351f,x+42,380f);lineTo(x+42,478f);close()};a.shape(q,0xff325580.toInt(),0xff101e36.toInt(),333f,478f);a.outline(q,0xff111c2c.toInt(),4f);a.stroke(x+21,350f,x+21,478f,0xff0b172a.toInt(),2f);a.stroke(x,409f,x+42,409f,0xff0b172a.toInt(),2f)}
        for(i in 0..5){val y=580f+i*30; a.stroke(0f,y,360f,y,0x44566780,1f)}
        for(i in -3..7)a.stroke(180f,550f,i*78f,760f,0x334f5e73,1f)
        for(i in 0..18){val y=i*43f;for((j,x) in listOf(-9f,337f).withIndex()){a.stone(x+(i%2)*2,y,32f,42f,i*17+j);if(i%4==0)a.stone(x-2,y,36f,11f,100+i+j)}}
        for(i in 0..14){val t=PI+i*PI/14;val x=180f+163*cos(t).toFloat();val y=83f+68*sin(t).toFloat();canvas.save();canvas.rotate((t*180/PI+90).toFloat(),x,y);a.stone(x-18,y-13,36f,26f,390+i);canvas.restore()}
        a.banner(34f,31f,34f,61f,false);a.banner(292f,31f,34f,61f,false);a.banner(7f,252f,27f,68f);a.banner(326f,252f,27f,68f)
        for(x in listOf(14f,346f))for(y in listOf(166f,465f,685f))a.lantern(x,y,.78f)
        a.leaves(13f,85f,false,1);a.leaves(347f,95f,true,2);a.leaves(11f,560f,false,3);a.leaves(349f,575f,true,4)
        val random=Random(311);for(i in 0..95){val x=random.nextFloat()*320+20;val y=random.nextFloat()*740+10;a.ellipse(x,y,if(i%12==0)1.1f else .5f,.7f,0x66edca81)}
        canvas.restore()
    }
    override fun setAlpha(alpha:Int){}
    override fun setColorFilter(colorFilter:ColorFilter?){}
    @Deprecated("Drawable opacity") override fun getOpacity()=PixelFormat.TRANSLUCENT
}

/** Separate illustrated locations for the primary screens. */
class RoomPortrait(context:Context,private val room:Int):View(context){
    init{importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    override fun onDraw(canvas:Canvas){
        val s=min(width/340f,height/142f);if(s<=0)return
        canvas.save();canvas.translate((width-340*s)/2,(height-142*s)/2);canvas.scale(s,s)
        val a=Painter(canvas);a.rounded(0f,0f,340f,142f,12f,0xff35445e.toInt(),0xff131d31.toInt())
        for(i in 0..7){val y=i*18f;for(j in 0..7){val x=j*48f-(i%2)*24;a.stone(x,y,47f,17f,900+i*13+j)}}
        val arch=Path().apply{moveTo(115f,123f);lineTo(115f,61f);quadTo(115f,18f,170f,8f);quadTo(225f,18f,225f,61f);lineTo(225f,123f);close()}
        a.shape(arch,0xff203b58.toInt(),0xff0c1729.toInt(),8f,123f);a.outline(arch,0xff737b89.toInt(),4f);a.light(170f,75f,75f)
        a.banner(37f,9f,34f,64f);a.banner(269f,9f,34f,64f,false);a.lantern(87f,52f);a.lantern(253f,52f)
        a.rounded(0f,123f,340f,19f,2f,0xff4a5061.toInt(),0xff242e41.toInt())
        when(room){
            0->{a.keyboard(117f,76f,106f,24f,10);a.stroke(130f,103f,206f,124f,0xffaa8053.toInt(),4f);a.stroke(206f,103f,130f,124f,0xffaa8053.toInt(),4f);a.rounded(151f,57f,37f,18f,2f,0xfff3e5c4.toInt(),0xffb6a58c.toInt());a.stroke(169f,58f,169f,74f,0xff71604d.toInt())}
            1->{for(i in 0..4){a.stone(106f+i*18,119f-i*11,106f-i*13,12f,200+i,true)};a.chest(159f,50f,46f,33f)}
            2->{a.keyboard(103f,78f,134f,27f,14);a.rounded(142f,34f,56f,35f,4f,0xff252e43.toInt(),0xff0e1524.toInt());for(i in 0..3)a.rounded(149f+i*11,42f+i*3,8f,18f-i*3,2f,0xff84ac9d.toInt(),0xff496f69.toInt())}
            else->{a.chest(143f,84f,54f,37f);for(i in 0..2)a.star(143f+i*27,62f,10f,true);a.ellipse(170f,30f,13f,13f,HallColors.pale,0xffb77d37.toInt())}
        }
        a.leaves(12f,35f,false,80);a.leaves(328f,34f,true,81)
        canvas.restore()
    }
}

/** Small guide; visual only, the actual guidance is native Russian text. */
class CatMentor(context:Context,private var mood:Int=0):View(context){
    fun setExpression(value:Int){mood=value.coerceIn(0,2);invalidate()}
    init{importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    override fun onDraw(canvas:Canvas){
        val s=min(width/104f,height/110f);if(s<=0)return
        canvas.save();canvas.translate((width-104*s)/2,(height-110*s)/2);canvas.scale(s,s)
        val a=Painter(canvas);a.light(53f,54f,52f)
        a.ellipse(53f,101f,43f,6f,0x66411129)
        val tail=Path().apply{moveTo(28f,96f);cubicTo(-1f,95f,4f,61f,18f,68f);cubicTo(27f,73f,12f,80f,20f,87f);quadTo(24f,90f,33f,85f);close()}
        a.shape(tail,0xff50556c.toInt(),0xff181f33.toInt(),65f,98f);a.outline(tail,0xffd3aa72.toInt(),.8f)
        val cloak=Path().apply{moveTo(37f,53f);quadTo(20f,70f,17f,101f);quadTo(45f,88f,79f,101f);lineTo(69f,54f);close()}
        a.shape(cloak,0xffa05b54.toInt(),0xff552c3a.toInt(),53f,101f);a.outline(cloak,0xffd79c5b.toInt(),1.1f)
        a.ellipse(54f,79f,23f,24f,0xff555a71.toInt(),0xff21283b.toInt())
        a.ellipse(43f,98f,13f,6f,0xff424a60.toInt(),0xff171f32.toInt());a.ellipse(66f,98f,13f,6f,0xff424a60.toInt(),0xff171f32.toInt())
        for((i,x) in listOf(29f,76f).withIndex()){
            val ear=if(i==0)a.polygon(x-5,34f,x-3,3f,x+22,21f)else a.polygon(x+5,34f,x+3,3f,x-22,21f)
            a.shape(ear,0xff66677b.toInt(),0xff252c40.toInt(),3f,34f);a.outline(ear,0xffd3aa72.toInt(),1.2f)
            val inner=if(i==0)a.polygon(x+1,25f,x+1,10f,x+13,22f)else a.polygon(x-1,25f,x-1,10f,x-13,22f);a.shape(inner,0xffbd8d80.toInt(),0xff614c60.toInt(),10f,25f)
        }
        a.ellipse(53f,37f,34f,28f,0xff62677c.toInt(),0xff222a40.toInt())
        a.ellipse(53f,51f,17f,9f,0xff77768a.toInt(),0xff3a4359.toInt())
        for(x in listOf(40f,66f)){
            if(mood==1){val smile=Path().apply{moveTo(x-7,37f);quadTo(x,29f,x+7,37f)};a.outline(smile,HallColors.pale,2.4f)}
            else{a.ellipse(x,36f,7f,7.5f,0xffffdd8e.toInt(),0xffbb873d.toInt());a.ellipse(x,36f,if(mood==2)2f else 2.7f,5.5f,0xff192336.toInt());a.ellipse(x-2f,33f,1.4f,1.6f,Color.WHITE)}
        }
        a.shape(a.polygon(49f,46f,57f,46f,53f,50f),0xffdcab9a.toInt());a.stroke(53f,50f,53f,54f,0xff171e30.toInt(),1.1f)
        val mouth=Path().apply{moveTo(45f,53f);quadTo(49f,58f,53f,54f);quadTo(57f,58f,61f,53f)};a.outline(mouth,0xff192236.toInt(),1.5f)
        for(i in 0..2){a.stroke(31f,47f+i*4,11f,44f+i*6,0xffc0b7ad.toInt(),.65f);a.stroke(75f,47f+i*4,95f,44f+i*6,0xffc0b7ad.toInt(),.65f)}
        a.rounded(34f,60f,38f,8f,3f,0xffb86b55.toInt(),0xff6b3640.toInt());a.ellipse(53f,72f,10f,10f,HallColors.pale,0xffa66d29.toInt());a.text("♪",53f,76f,15f,0xff543b29.toInt())
        canvas.restore()
    }
}

/** Detailed gate with distinct first-world icons and real, not decorative, state. */
class PaintedGate(context:Context,private val number:Int,private val open:Boolean,private val stars:Int,private val focus:Boolean):View(context){
    init{importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    override fun onDraw(canvas:Canvas){
        val s=min(width/168f,height/112f);if(s<=0)return
        canvas.save();canvas.translate((width-168*s)/2,(height-112*s)/2);canvas.scale(s,s)
        val a=Painter(canvas);if(focus)a.light(84f,55f,82f)
        val q=Path().apply{moveTo(14f,92f);lineTo(14f,56f);cubicTo(14f,2f,154f,2f,154f,56f);lineTo(154f,92f);close()}
        a.shape(q,if(open)0xff51443b.toInt()else 0xff26364e.toInt(),if(open)0xff201d25.toInt()else 0xff101b2c.toInt(),10f,94f);a.outline(q,0xff101a2b.toInt(),3f)
        if(focus)a.light(84f,61f,52f)
        for(i in 0..10){val t=PI+i*PI/10;val x=84+67*cos(t).toFloat();val y=56+43*sin(t).toFloat();canvas.save();canvas.rotate((t*180/PI+90).toFloat(),x,y);a.stone(x-11,y-8,22f,16f,number*91+i,focus);canvas.restore()}
        for(i in 0..2)for(x in listOf(4f,144f))a.stone(x,54f+i*15,20f,15f,number*39+i,focus)
        if(focus){a.leaves(22f,43f,false,number);a.leaves(146f,43f,true,number+5)}
        val n=(number-1)%10
        when(n){
            0->{a.keyboard(55f,43f,58f,18f);a.stroke(60f,63f,106f,83f,0xffc29865.toInt(),3f);a.stroke(106f,63f,60f,83f,0xffc29865.toInt(),3f)}
            1->{a.rounded(59f,58f,38f,10f,4f,0xffb58857.toInt(),0xff694c3a.toInt());for(x in listOf(63f,93f))a.stroke(x,68f,x,83f,0xffa07a57.toInt(),3f);a.rounded(97f,40f,7f,26f,2f,0xff9e7550.toInt())}
            2->{a.rounded(47f,41f,74f,39f,5f,0xff5d708a.toInt(),0xff1f344b.toInt());val wave=Path();for(i in 0..60){val x=54f+i;val y=61f-10*sin(i*.27).toFloat();if(i==0)wave.moveTo(x,y)else wave.lineTo(x,y)};a.outline(wave,0xffb3d5d6.toInt(),2f)}
            3->{a.keyboard(48f,42f,72f,36f)}
            4->{a.rounded(59f,34f,48f,51f,3f,0xffe8d7ae.toInt(),0xffa88e6e.toInt());for(i in 0..4)a.stroke(65f,45f+i*5,101f,45f+i*5,0xff7c7464.toInt(),.7f);a.text("♪",82f,70f,26f,0xff34425c.toInt())}
            5->{a.keyboard(42f,48f,84f,31f,14)}
            6->{a.keyboard(43f,40f,82f,22f,14);a.stroke(55f,73f,112f,73f,HallColors.gold,1.8f);a.stroke(112f,73f,106f,67f,HallColors.gold,1.8f);a.stroke(112f,73f,106f,79f,HallColors.gold,1.8f)}
            7->{a.ellipse(84f,66f,17f,15f,0xffd7b58c.toInt(),0xff99775e.toInt());for(i in 0..4){val x=67f+i*8;val y=41f+abs(i-2)*5;a.stroke(x,63f,x,y,0xffd7b58c.toInt(),7f)}}
            8->{a.stroke(64f,78f,101f,41f,HallColors.gold,2.8f);a.stroke(101f,41f,89f,43f,HallColors.gold,2.8f);a.stroke(101f,41f,99f,53f,HallColors.gold,2.8f);a.text("♪",61f,81f,23f)}
            else->{a.chest(53f,43f,62f,40f)}
        }
        if(!open){a.rounded(14f,34f,140f,57f,2f,0x55101a2a);a.rounded(73f,60f,22f,19f,4f,HallColors.pale,0xffb07b35.toInt());val lock=Path().apply{moveTo(77f,60f);lineTo(77f,52f);quadTo(84f,40f,91f,52f);lineTo(91f,60f)};a.outline(lock,HallColors.gold,3.2f);a.ellipse(84f,68f,2f,3f,0xff5d442a.toInt())}
        a.rounded(65f,0f,38f,24f,6f,if(focus)HallColors.pale else 0xffcebd9f.toInt(),if(focus)0xffbf8434.toInt()else 0xff907963.toInt());a.text(number.toString(),84f,18f,15f,0xff33271f.toInt())
        a.rounded(42f,92f,84f,19f,7f,0xff142035.toInt(),0xff0b1423.toInt());for(i in 0..2)a.star(65f+i*19,101f,6.8f,i<stars)
        canvas.restore()
    }
}

class StairConnector(context:Context,private val side:Int):View(context){
    init{importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    override fun onDraw(canvas:Canvas){
        val s=min(width/100f,height/28f);if(s<=0)return
        canvas.save();canvas.translate((width-100*s)/2,(height-28*s)/2);canvas.scale(s,s)
        val a=Painter(canvas);val dir=if(side==1)-1f else 1f
        for(i in 0..4){val x=50f+dir*(i-2)*13;val y=4f+i*4; a.stone(x-11,y,22f,8f,800+i);a.ellipse(x,y+2,1.6f,1.6f,HallColors.pale);if(i%2==0)a.light(x,y+2,6f)}
        canvas.restore()
    }
}
