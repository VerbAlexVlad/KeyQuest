package ru.keyquest.app

import android.content.Context
import android.graphics.*
import android.graphics.drawable.Drawable
import android.graphics.drawable.GradientDrawable
import android.view.View
import ru.keyquest.core.Skill
import kotlin.math.*

/** All art is original, offline and resolution-independent. No text is baked into the decoration. */
object CastleSkin {
    fun color(s:String)=Color.parseColor(s)
    fun panel(fill:Int,stroke:Int,primary:Boolean=false,radius:Float=16f)=GradientDrawable(
        GradientDrawable.Orientation.TOP_BOTTOM,
        intArrayOf(if(primary)color("#FFE4A0") else mix(fill,Color.WHITE,.10f),fill,if(primary)color("#B87826") else mix(fill,Color.BLACK,.23f))
    ).apply{cornerRadius=radius;setStroke(2,stroke)}
    fun mix(a:Int,b:Int,t:Float)=Color.rgb((Color.red(a)*(1-t)+Color.red(b)*t).toInt(),(Color.green(a)*(1-t)+Color.green(b)*t).toInt(),(Color.blue(a)*(1-t)+Color.blue(b)*t).toInt())
}
private class Ink(val c:Canvas){
    val p=Paint(Paint.ANTI_ALIAS_FLAG)
    fun rect(x:Float,y:Float,w:Float,h:Float,r:Float,color:Int){p.shader=null;p.style=Paint.Style.FILL;p.color=color;c.drawRoundRect(x,y,x+w,y+h,r,r,p)}
    fun circle(x:Float,y:Float,r:Float,color:Int){p.shader=null;p.style=Paint.Style.FILL;p.color=color;c.drawCircle(x,y,r,p)}
    fun line(x:Float,y:Float,X:Float,Y:Float,color:Int,width:Float=2f){p.shader=null;p.style=Paint.Style.STROKE;p.strokeWidth=width;p.strokeCap=Paint.Cap.ROUND;p.color=color;c.drawLine(x,y,X,Y,p);p.style=Paint.Style.FILL}
    fun path(path:Path,color:Int,stroke:Float=0f){p.shader=null;p.color=color;p.style=if(stroke>0)Paint.Style.STROKE else Paint.Style.FILL;p.strokeWidth=stroke;p.strokeJoin=Paint.Join.ROUND;p.strokeCap=Paint.Cap.ROUND;c.drawPath(path,p);p.style=Paint.Style.FILL}
    fun label(s:String,x:Float,y:Float,size:Float,color:Int=0xfff8e6bf.toInt()){p.shader=null;p.color=color;p.style=Paint.Style.FILL;p.typeface=Typeface.create("sans-serif",Typeface.BOLD);p.textAlign=Paint.Align.CENTER;p.textSize=size;c.drawText(s,x,y,p)}
    fun glow(x:Float,y:Float,r:Float){p.style=Paint.Style.FILL;p.shader=RadialGradient(x,y,r,intArrayOf(0x99ffc967.toInt(),0x22ffc967,0x00ffc967),null,Shader.TileMode.CLAMP);c.drawCircle(x,y,r,p);p.shader=null}
    fun arrow(x:Float,y:Float,X:Float,Y:Float,color:Int=0xffe6bd63.toInt()){line(x,y,X,Y,color,2.7f);val a=atan2(Y-y,X-x);path(Path().apply{moveTo(X,Y);lineTo(X-9*cos(a-.48f),Y-9*sin(a-.48f));lineTo(X-9*cos(a+.48f),Y-9*sin(a+.48f));close()},color)}
    fun star(x:Float,y:Float,r:Float,on:Boolean){val shape=Path();for(i in 0..9){val a=(-PI/2+i*PI/5).toFloat();val d=if(i%2==0)r else r*.46f;val X=x+cos(a)*d;val Y=y+sin(a)*d;if(i==0)shape.moveTo(X,Y)else shape.lineTo(X,Y)};shape.close();path(shape,if(on)0xffffd477.toInt() else 0xff243044.toInt());path(shape,if(on)0xffa7732b.toInt() else 0xff8390a1.toInt(),1.1f)}
}
class CastleBackdrop(private val light:Boolean):Drawable(){
    override fun draw(canvas:Canvas){
        val b=bounds;if(b.width()<=0||b.height()<=0)return
        canvas.save();canvas.translate(b.left.toFloat(),b.top.toFloat());canvas.scale(b.width()/360f,b.height()/720f)
        val a=Ink(canvas);val p=a.p
        p.shader=LinearGradient(0f,0f,350f,720f,if(light)intArrayOf(0xfffff8e7.toInt(),0xffe6d9bb.toInt())else intArrayOf(0xff25354c.toInt(),0xff101b2d.toInt(),0xff0a1220.toInt()),null,Shader.TileMode.CLAMP)
        canvas.drawRect(0f,0f,360f,720f,p);p.shader=null
        val stone=if(light)0xffc7b99f.toInt()else 0xff3d4b62.toInt()
        for(i in 0..10){val t=PI+i*PI/10;val x=180f+172f*cos(t).toFloat();val y=83f+74f*sin(t).toFloat();canvas.save();canvas.rotate((t*180/PI+90).toFloat(),x,y);a.rect(x-20,y-12,40f,23f,4f,CastleSkin.mix(stone,Color.BLACK,(i%3)*.07f));a.line(x-16,y-8,x+16,y-8,0x557c8a9b,1.3f);canvas.restore()}
        for(i in 0..15){val y=i*49f;val tint=CastleSkin.mix(stone,Color.BLACK,(i%3)*.07f);a.rect(-8f,y,25f,44f,5f,tint);a.rect(343f,y,25f,44f,5f,tint);a.line(4f,y+4,15f,y+4,0x557c8a9b,1.3f);a.line(346f,y+4,358f,y+4,0x557c8a9b,1.3f)}
        for(x in listOf(11f,349f))for(y in listOf(126f,460f)){a.glow(x,y,45f);a.rect(x-5,y-12,10f,23f,3f,0xff94602e.toInt());a.rect(x-3,y-9,6f,16f,1f,0xffffd88a.toInt());a.line(x-7,y+13,x+7,y+13,0xffd49a4b.toInt(),2f)}
        if(!light)for(i in 0..55){val x=(i*67%318+21).toFloat();val y=(i*113%712).toFloat();a.circle(x,y,if(i%9==0)1.3f else .55f,0x66e8c982)}
        canvas.restore()
    }
    override fun setAlpha(alpha:Int){}
    override fun setColorFilter(filter:ColorFilter?){}
    @Deprecated("Drawable opacity") override fun getOpacity()=PixelFormat.TRANSLUCENT
}
/** Decorative gate: each state is rendered from actual progress, not pre-rendered labels. */
class CastleGate(context:Context,private val number:Int,private val unlocked:Boolean,private val stars:Int,private val motif:Int):View(context){
    init{importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    override fun onDraw(canvas:Canvas){
        val s=min(width/156f,height/112f);canvas.save();canvas.translate((width-156*s)/2,(height-112*s)/2);canvas.scale(s,s)
        val a=Ink(canvas);val gold=0xfff1c36d.toInt();val slate=0xff536079.toInt()
        if(unlocked)a.glow(78f,55f,77f)
        val opening=Path().apply{moveTo(18f,96f);lineTo(18f,55f);cubicTo(18f,1f,138f,1f,138f,55f);lineTo(138f,96f);close()}
        a.path(opening,if(unlocked)0xff654b2d.toInt() else 0xff182336.toInt())
        for(i in 0..8){val ang=PI+i*PI/8;val x=78+63*cos(ang).toFloat();val y=55+48*sin(ang).toFloat();canvas.save();canvas.rotate((ang*180/PI+90).toFloat(),x,y);a.rect(x-12,y-8,24f,16f,3f,if(unlocked)CastleSkin.mix(0xff906e44.toInt(),gold,.25f+(i%3)*.13f)else CastleSkin.mix(slate,Color.BLACK,(i%3)*.09f));a.line(x-9,y-5,x+9,y-5,if(unlocked)0xffecd192.toInt()else 0xff8590a0.toInt(),1f);canvas.restore()}
        for(i in 0..2)for(x in listOf(7f,129f))a.rect(x,54f+i*16,20f,15f,3f,if(unlocked)0xff9c784a.toInt()else slate)
        if(unlocked){if(number%10==0)chest(a,78f,59f)else symbol(a,motif,78f,58f,33f,gold)}else{
            symbol(a,motif,78f,58f,33f,0xff617088.toInt())
            a.rect(68f,55f,20f,17f,4f,gold);a.path(Path().apply{moveTo(72f,55f);lineTo(72f,48f);quadTo(78f,37f,84f,48f);lineTo(84f,55f)},gold,3f);a.circle(78f,62f,2.4f,0xff5d4326.toInt())
        }
        a.rect(61f,1f,34f,24f,5f,if(unlocked)gold else 0xffae9984.toInt());a.label(number.toString(),78f,19f,15f,0xff291e17.toInt())
        a.rect(37f,91f,82f,20f,8f,0xff142035.toInt());for(i in 0..2)a.star(62f+i*16,101f,6f,i<stars)
        canvas.restore()
    }
    private fun chest(a:Ink,x:Float,y:Float){a.rect(x-24,y-16,48f,32f,5f,0xff7c4c28.toInt());a.rect(x-24,y-18,48f,13f,5f,0xffd19a43.toInt());for(dx in listOf(-17f,12f))a.rect(x+dx,y-18,5f,34f,1f,0xfff1c36d.toInt());a.rect(x-5,y-2,10f,11f,2f,0xffffd477.toInt())}
}
private fun symbol(a:Ink,n:Int,x:Float,y:Float,size:Float,color:Int){
    val c=a.c;c.save();c.translate(x,y);c.scale(size/40,size/40)
    when(n%4){
        0->{a.rect(-23f,-13f,46f,28f,4f,color);for(i in 0..6){a.rect(-21f+i*6,0f,5f,13f,1f,0xfff5ead7.toInt());if(i in listOf(0,1,3,4,5))a.rect(-17f+i*6,0f,3f,8f,0f,0xff172236.toInt())}}
        1->{a.circle(-10f,12f,8f,color);a.line(-3f,10f,-3f,-19f,color,3f);a.path(Path().apply{moveTo(-3f,-19f);quadTo(22f,-13f,10f,3f);quadTo(13f,-8f,-3f,-9f);close()},color)}
        2->{a.circle(0f,0f,20f,color);a.circle(0f,0f,16f,0xff18263a.toInt());a.line(0f,0f,0f,-11f,color,3f);a.line(0f,0f,9f,4f,color,3f)}
        else->{a.path(Path().apply{moveTo(-21f,-13f);quadTo(-8f,-20f,0f,-10f);quadTo(8f,-20f,21f,-13f);lineTo(21f,13f);quadTo(8f,8f,0f,18f);quadTo(-8f,8f,-21f,13f);close()},color);a.line(0f,-10f,0f,18f,0xff795c33.toInt(),2f)}
    };c.restore()
}
class CastleNavIcon(context:Context,private val index:Int,private val color:Int):View(context){
    init{importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_NO}
    override fun onDraw(canvas:Canvas){
        val s=min(width/40f,height/40f);canvas.save();canvas.translate((width-40*s)/2,(height-40*s)/2);canvas.scale(s,s)
        val a=Ink(canvas)
        when(index){
            0->{a.path(Path().apply{moveTo(2f,13f);lineTo(20f,4f);lineTo(38f,13f);lineTo(20f,22f);close()},color);a.path(Path().apply{moveTo(9f,20f);lineTo(20f,26f);lineTo(31f,20f);lineTo(31f,29f);quadTo(20f,36f,9f,29f);close()},color);a.line(36f,15f,36f,29f,color,2f)}
            1->{a.path(Path().apply{moveTo(3f,7f);lineTo(15f,3f);lineTo(25f,9f);lineTo(37f,4f);lineTo(37f,32f);lineTo(25f,37f);lineTo(15f,31f);lineTo(3f,36f);close()},color,2.8f);a.line(15f,4f,15f,31f,color,2f);a.line(25f,9f,25f,36f,color,2f)}
            2->{a.rect(3f,6f,34f,29f,5f,color);for(i in 0..4){a.rect(6f+i*5.7f,9f,4.6f,23f,1f,0xff263246.toInt());if(i!=2)a.rect(9f+i*5.7f,9f,3f,13f,1f,color)}}
            else->{a.circle(20f,12f,8f,color);a.path(Path().apply{moveTo(5f,35f);quadTo(5f,23f,20f,23f);quadTo(35f,23f,35f,35f);close()},color)}
        };canvas.restore()
    }
}
data class VisualScene(val kind:String,val caption:String,val notes:List<Int> = emptyList())
object LessonScenes {
    private fun v(k:String,c:String,vararg n:Int)=VisualScene(k,c,n.toList())
    private val map=mapOf(
      Skill.SETUP to listOf(
        listOf(v("stand","Проверь, что стойка не качается, а синтезатор стоит ровно."),v("center","Сядь лицом к середине клавиатуры."),v("feet","Обе стопы полностью опираются на пол."),v("shoulders","Подними плечи, затем мягко опусти. Не зажимай их.")),
        listOf(v("tone","TONE → 001. Это схема действия, а не точная копия панели."),v("split","Для урока выбери один тембр, без SPLIT, LAYER и сопровождения.")),
        listOf(v("transpose","Trans. = 0: нажатая клавиша сохраняет исходную высоту.")),
        listOf(v("shoulders","Свободные плечи и кисти. При боли прекрати упражнение."),v("midi","MIDI видит нажатие и отпускание, но не посадку и пальцы."))
      ),
      Skill.POSTURE to listOf(listOf(v("height","Предплечье и кисть примерно на одной линии; настрой высоту сиденья.")),listOf(v("wrist","Слева естественное запястье, справа сильный залом."),v("handRight","Пальцы слегка округлены, не сжимай их.")),listOf(v("shoulders","Свободные плечи и локти; не фиксируй их силой.")),listOf(v("midi","Самостоятельно проверяй положение тела: MIDI не видит осанку."))),
      Skill.SOUND to listOf(listOf(v("frequency","За одно и то же время более высокий звук совершает больше колебаний.")),listOf(v("amplitude","Одинаковая частота, различная амплитуда.")),listOf(v("timbre","Одна клавиша, разные тембры: форма колебаний различается.")),listOf(v("octave","C4 → C5: один и тот же класс ноты, на октаву выше.",60,72))),
      Skill.BLACK to listOf(listOf(v("groups","Найди группы из двух и трёх чёрных клавиш.",61,63,66,68,70)),listOf(v("keys","До находится непосредственно слева от двух чёрных.",60)),listOf(v("keys","Фа находится непосредственно слева от трёх чёрных.",65)),listOf(v("keys","Ми–фа и си–до: между этими белыми клавишами нет чёрной.",64,65,71,72))),
      Skill.LETTER to listOf(listOf(v("keys","До C, ре D, ми E.",60,62,64)),listOf(v("keys","Фа F, соль G.",65,67)),listOf(v("keys","Ля A, си B.",69,71)),listOf(v("keys","C D E F G A B и снова C.",60,62,64,65,67,69,71,72))),
      Skill.KEY to listOf(listOf(v("keys","Два ориентира: до и фа.",60,65)),listOf(v("keys","Порядок белых клавиш от до до си.",60,62,64,65,67,69,71)),listOf(v("range","Клавиша C4 на 76-клавишном WK-240: 33-я слева.",60)),listOf(v("octave","Для зачёта C4 и C5 не взаимозаменяемы.",60,72))),
      Skill.OCTAVE to listOf(listOf(v("octave","От до до следующего до — 12 полутонов.",60,72)),listOf(v("range","C3 = 48, C4 = 60, C5 = 72.",48,60,72)),listOf(v("range","Слева малая, затем первая и вторая октавы.",48,60,72)),listOf(v("frequency","При подъёме на октаву частота основного тона удваивается."))),
      Skill.FINGERS to listOf(listOf(v("handRight","Правая рука: от большого пальца 1 до мизинца 5."),v("handLeft","Левая рука: нумерация та же.")),listOf(v("fingersRight","До–соль правой рукой: 1–2–3–4–5.",60,62,64,65,67)),listOf(v("fingersLeft","До–соль левой рукой: 5–4–3–2–1.",48,50,52,53,55)),listOf(v("handRight","Номера пальцев обозначают аппликатуру, а не высоту звука."))),
      Skill.EAR to listOf(listOf(v("higher","Сравни первую и вторую высоту.",60,67)),listOf(v("amplitude","Громче — не обязательно выше.")),listOf(v("lower","Соль–до: движение вниз.",67,60)),listOf(v("higher","Послушай пару, затем попробуй напеть и повторить.",62,65))),
      Skill.FIRST to listOf(listOf(v("melody","До–ре–ми–фа | соль–фа–до.",60,62,64,65,67,65,60)),listOf(v("phrase","Сначала 4 ноты, затем 3, после этого соедини.",60,62,64,65,67,65,60)),listOf(v("pulse","50 BPM: равномерная четвертная доля каждые 1,2 секунды.")),listOf(v("melody","Смотри на порядок звуков, ритм и длительность.",60,62,64,65,67,65,60)))
    )
    fun scenes(skill:Skill,index:Int)=map[skill]?.getOrNull(index).orEmpty()
}
/** Teaching diagrams: layouts are schematic, anatomical positions are approximate. */
class LessonIllustration(context:Context,private val scene:VisualScene):View(context){
    private val ink=0xfff2e4c9.toInt();private val gold=0xffeabd69.toInt();private val green=0xff8fd6aa.toInt();private val red=0xffe89283.toInt();private val skin=0xffd6a77f.toInt()
    init{contentDescription=scene.caption;importantForAccessibility=IMPORTANT_FOR_ACCESSIBILITY_YES}
    override fun onDraw(canvas:Canvas){
        val scale=min(width/320f,height/184f);canvas.save();canvas.translate((width-320*scale)/2,(height-184*scale)/2);canvas.scale(scale,scale)
        val a=Ink(canvas);a.rect(0f,0f,320f,184f,12f,0xff172438.toInt());a.rect(5f,5f,310f,174f,9f,0xff22334a.toInt())
        when(scene.kind){
            "stand"->{keyboard(a,40f,40f,240f,39f,48,72,emptyList(),false);a.line(83f,80f,231f,155f,ink,8f);a.line(231f,80f,83f,155f,ink,8f);a.line(68f,155f,102f,155f,ink,5f);a.line(215f,155f,250f,155f,ink,5f);a.line(28f,161f,292f,161f,green,2f);a.arrow(35f,25f,35f,69f);a.arrow(285f,25f,285f,69f);a.label("✓",160f,139f,25f,green)}
            "center"->{keyboard(a,22f,25f,276f,57f,48,83,emptyList(),false);a.line(160f,10f,160f,163f,gold,2f);a.circle(160f,112f,22f,skin);a.rect(126f,132f,68f,34f,13f,0xff6084a5.toInt());a.arrow(160f,95f,160f,63f);a.label("ЦЕНТР",160f,19f,10f)}
            "feet"->{for(x in listOf(95f,216f)){a.line(x,24f,x,132f,0xff6383a4.toInt(),24f);a.rect(x-12,123f,53f,20f,7f,skin);a.arrow(x+35,95f,x+35,141f,green)};a.line(20f,145f,300f,145f,ink,3f);a.label("✓ Обе стопы на полу",160f,170f,14f,green)}
            "shoulders"->{person(a,84f,55f,false);person(a,235f,55f,true);a.label("✓",84f,157f,24f,green);a.label("×",235f,157f,28f,red);a.arrow(55f,63f,55f,88f,green);a.arrow(205f,95f,205f,62f,red)}
            "height"->{a.line(24f,151f,298f,151f,ink,2f);a.rect(61f,102f,55f,9f,4f,gold);a.line(67f,111f,67f,151f,ink,5f);a.circle(95f,38f,17f,skin);a.line(95f,58f,95f,102f,0xff6084a5.toInt(),20f);a.line(96f,101f,144f,111f,0xff6084a5.toInt(),15f);a.line(144f,111f,143f,146f,0xff6084a5.toInt(),13f);a.rect(137f,143f,27f,8f,3f,skin);a.line(96f,67f,123f,80f,skin,11f);a.line(123f,80f,244f,80f,skin,10f);keyboard(a,180f,87f,111f,29f,60,72,emptyList(),false);a.line(280f,116f,280f,151f,ink,5f);a.line(119f,68f,260f,68f,green,2f);a.label("Предплечье ≈ кисть",191f,55f,13f,green)}
            "wrist"->{for(i in 0..1){val x=18f+i*156;a.line(x,86f,x+58,86f,skin,14f);a.line(x+58,86f,x+105,if(i==0)86f else 111f,skin,11f);for(j in 0..3)a.line(x+102+j*6,if(i==0)86f else 110f,x+105+j*6,125f,skin,5f);a.rect(x+75,130f,65f,15f,3f,ink);a.label(if(i==0)"✓" else "×",x+69,42f,27f,if(i==0)green else red)}}
            "handRight","handLeft"->{hand(a,scene.kind=="handLeft")}
            "tone","transpose","split"->{a.rect(22f,25f,276f,132f,9f,0xff101d30.toInt());a.rect(108f,41f,104f,48f,5f,0xffb6cba3.toInt());a.label(when(scene.kind){"tone"->"001";"transpose"->"Trans. 0";else->"ONE TONE"},160f,71f,16f,0xff273b2a.toInt());for((i,t) in listOf("TONE","FUNCTION","SPLIT","LAYER").withIndex()){val x=32f+i*64;a.rect(x,101f,58f,25f,5f,if((scene.kind=="tone"&&i==0)||(scene.kind=="transpose"&&i==1))gold else 0xff475970.toInt());a.label(t,x+29,117f,9f,if((scene.kind=="tone"&&i==0)||(scene.kind=="transpose"&&i==1))0xff32251c.toInt()else ink)};if(scene.kind=="split")a.label("SPLIT OFF   •   LAYER OFF",160f,145f,12f,green)}
            "midi"->{keyboard(a,30f,37f,165f,56f,60,72,listOf(60),false);a.rect(238f,26f,48f,106f,8f,ink);a.rect(243f,33f,38f,87f,4f,0xff172438.toInt());a.label("60",262f,68f,15f,green);a.arrow(198f,65f,237f,65f);a.label("Note On / Off",160f,157f,14f)}
            "frequency","amplitude","timbre"->{wave(a,50f,if(scene.kind=="amplitude")9f else 18f,2f,0);wave(a,125f,if(scene.kind=="amplitude")25f else 18f,if(scene.kind=="frequency")4f else 2f,if(scene.kind=="timbre")1 else 0);a.label(if(scene.kind=="amplitude")"Тише" else "Звук 1",53f,26f,12f);a.label(if(scene.kind=="amplitude")"Громче" else "Звук 2",53f,101f,12f)}
            "higher","lower","melody","phrase"->{val ns=scene.notes.ifEmpty{listOf(60,64)};val minN=ns.minOrNull()!!;val maxN=ns.maxOrNull()!!;var last:Pair<Float,Float>?=null;for((i,n) in ns.withIndex()){val x=33f+i*254f/(ns.size-1).coerceAtLeast(1);val y=133f-(n-minN)*82f/(maxN-minN).coerceAtLeast(1);last?.let{a.line(it.first,it.second,x,y,gold,2f)};a.circle(x,y,9f,if(scene.kind=="phrase"&&i>=4)green else gold);a.label(noteName(n),x,y-15f,11f);last=x to y};if(scene.kind=="phrase")a.line(168f,35f,168f,151f,ink,1f);a.label(if(scene.kind=="lower")"НИЖЕ" else if(scene.kind=="higher")"ВЫШЕ" else "Слушай и повторяй",160f,171f,12f)}
            "pulse"->{for(i in 0..3){val x=42f+i*78;a.circle(x,86f,18f,if(i==0)gold else 0xff7185a2.toInt());a.label((i+1).toString(),x,91f,14f,0xff142135.toInt());a.label(String.format(java.util.Locale.US,"%.1f",i*1.2),x,128f,12f)};a.line(42f,49f,276f,49f,ink,2f);a.label("50 BPM · 1,2 с на долю",160f,161f,13f)}
            "range"->{keyboard(a,14f,40f,292f,93f,28,103,scene.notes,false);for(n in scene.notes){val pos=14f+( (28 until n).count{it%12 in listOf(0,2,4,5,7,9,11)}+.5f)*292f/(28..103).count{it%12 in listOf(0,2,4,5,7,9,11)};a.arrow(pos,154f,pos,134f,gold);a.label("C"+(n/12-1),pos,170f,10f,gold)}}
            "octave"->{keyboard(a,12f,42f,296f,90f,60,72,scene.notes,true);a.arrow(27f,29f,294f,29f);a.label("12 полутонов",160f,18f,12f)}
            "fingersRight","fingersLeft"->{val left=scene.kind=="fingersLeft";val low=if(left)48 else 60;keyboard(a,25f,68f,270f,92f,low,low+7,scene.notes,true);for(i in 0..4){val x=52f+i*54;a.circle(x,43f,13f,gold);a.label((if(left)5-i else i+1).toString(),x,48f,15f,0xff242019.toInt());a.arrow(x,58f,x,80f)}}
            else->{keyboard(a,16f,46f,288f,100f,60,72,scene.notes,true);if(scene.kind=="groups"){a.label("2",78f,30f,20f,gold);a.label("3",207f,30f,20f,gold)}}
        }
        canvas.restore()
    }
    private fun person(a:Ink,x:Float,y:Float,tense:Boolean){
        a.circle(x,y-22,19f,skin);a.rect(x-8,y-7,16f,17f,5f,skin);val h=if(tense)y-9 else y+13
        a.path(Path().apply{moveTo(x-28,h);quadTo(x,y+15,x+28,h);lineTo(x+20,y+79);lineTo(x-20,y+79);close()},0xff6a86a7.toInt())
        a.line(x-27,h+5,x-36,y+58,skin,12f);a.line(x+27,h+5,x+36,y+58,skin,12f)
        a.line(x-29,h,x-11,y+3,if(tense)red else green,3f);a.line(x+11,y+3,x+29,h,if(tense)red else green,3f)
    }
    private fun hand(a:Ink,left:Boolean){val c=a.c;c.save();if(left){c.translate(320f,0f);c.scale(-1f,1f)}
        a.rect(119f,83f,86f,74f,28f,skin);a.rect(145f,139f,43f,36f,8f,skin)
        val xs=listOf(105f,133f,157f,181f,203f);val ys=listOf(95f,35f,22f,35f,58f)
        for(i in 0..4){val x=xs[i];val y=ys[i];a.line(if(i==0)133f else x,if(i==0)123f else 103f,x,y,skin,17f)}
        c.restore();for(i in 0..4){val x=if(left)320-xs[i] else xs[i];a.circle(x,ys[i],11f,gold);a.label((i+1).toString(),x,ys[i]+4,12f,0xff2e2016.toInt())}
    }
    private fun wave(a:Ink,y:Float,amp:Float,cycles:Float,complex:Int){a.line(17f,y,303f,y,0xff70809a.toInt(),1f);val p=Path();for(i in 0..286){val t=i/286f;val z=sin(t*cycles*2*PI).toFloat()+(if(complex==1).32f*sin(t*cycles*6*PI).toFloat() else 0f);val yy=y-amp*z;if(i==0)p.moveTo(17f,yy)else p.lineTo(17f+i,yy)};a.path(p,gold,2.1f)}
    private fun noteName(n:Int)=listOf("До","До♯","Ре","Ре♯","Ми","Фа","Фа♯","Соль","Соль♯","Ля","Ля♯","Си")[n%12]
    private fun keyboard(a:Ink,x:Float,y:Float,w:Float,h:Float,low:Int,high:Int,selected:List<Int>,labels:Boolean){
        val whites=(low..high).filter{it%12 in listOf(0,2,4,5,7,9,11)};val kw=w/whites.size
        for((i,n) in whites.withIndex()){val active=n in selected;a.rect(x+i*kw+.45f,y,kw-.9f,h,if(kw>15)2f else .6f,if(active)gold else 0xfff4ead7.toInt());if(labels&&kw>=20){a.label(noteName(n),x+(i+.5f)*kw,y+h-17f,9f,0xff253349.toInt());a.label(listOf("C","D","E","F","G","A","B")[listOf(0,2,4,5,7,9,11).indexOf(n%12)],x+(i+.5f)*kw,y+h-5f,9f,0xff253349.toInt())}}
        for(n in low..high)if(n%12 !in listOf(0,2,4,5,7,9,11)){val i=whites.count{it<n};a.rect(x+i*kw-kw*.30f,y,kw*.60f,h*.58f,1f,if(n in selected)0xffc98d38.toInt() else 0xff152136.toInt())}
    }
}
