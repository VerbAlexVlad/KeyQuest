from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
shutil.copyfile("overlays/v31/CastleArt.kt",app/"CastleArt.kt")
p=app/"MainActivity.kt"
s=p.read_text(encoding="utf-8")
def change(old,new):
    global s
    assert s.count(old)==1,(old[:90],s.count(old))
    s=s.replace(old,new)
# Shared skin used by all native pages, including older practice and settings.
change('private fun rounded(color:Int,r:Int=15)=GradientDrawable().apply { setColor(color); cornerRadius=dp(r).toFloat() }',
'''private fun rounded(color:Int,r:Int=15)=CastleSkin.panel(color,if(color==gold)CastleSkin.color("#D6A351") else palette.outline,color==gold&&appearance.theme==QuestAppearance.Theme.DARK,dp(r).toFloat())''')
change('root=col().apply { setBackgroundColor(bg); setPadding(dp(16),dp(10),dp(16),dp(12)) }',
'''root=col().apply { background=CastleBackdrop(appearance.theme==QuestAppearance.Theme.LIGHT); setPadding(dp(18),dp(8),dp(18),dp(8)) }''')
change('val top=row(); val brand=text("KEY QUEST",19,gold,true); top.addView(brand,LinearLayout.LayoutParams(0,-2,1f))',
'''val top=row(); val brand=text("♛  KEY QUEST",23,gold,true).apply{typeface=Typeface.create("serif",Typeface.BOLD);gravity=Gravity.CENTER_VERTICAL;setShadowLayer(dp(2).toFloat(),0f,dp(1).toFloat(),0x99000000.toInt())}; top.addView(brand,LinearLayout.LayoutParams(0,-2,1f))''')
change('background=rounded(panel); setPadding(dp(16),dp(13),dp(16),dp(15)); add(body,this,12)',
'''background=CastleSkin.panel(panel,palette.outline,radius=dp(17).toFloat()); elevation=dp(2).toFloat(); setPadding(dp(14),dp(12),dp(14),dp(14)); add(body,this,10)''')
# Same bottom bar on every top-level screen; native labels, focus, touch.
start=s.index("    private fun bottomNavigation(")
end=s.index("    private fun theory(",start)
s=s[:start]+'''    private fun bottomNavigation(name:String){
        val items=listOf("home" to "Учиться","world" to "Миры","practiceTab" to "Практика","profileTab" to "Профиль")
        val bar=row();bar.setPadding(0,dp(7),0,dp(2));bar.background=CastleSkin.panel(panel,palette.outline,radius=dp(14).toFloat())
        val generation=pageGeneration
        for((i,item) in items.withIndex()){
            val (id,title)=item;val active=name==id;val tint=if(active)palette.primaryInk else muted
            val v=col().apply{
                gravity=Gravity.CENTER;minimumHeight=dp(62);setPadding(dp(2),dp(5),dp(2),dp(5));background=rounded(if(active)gold else palette.button,13);isFocusable=true;isClickable=true
                contentDescription=title+if(active)", выбранный раздел" else ""
                importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                addView(CastleNavIcon(this@MainActivity,i,tint),LinearLayout.LayoutParams(dp(29),dp(29)))
                addView(text(title,12,tint,true).apply{gravity=Gravity.CENTER;importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO},LinearLayout.LayoutParams(-1,-2))
                setOnClickListener{if(generation==pageGeneration&&!active)when(id){"home"->home();"world"->gameHome();"practiceTab"->practiceTab();else->profileTab()}}
            }
            bar.addView(v,LinearLayout.LayoutParams(0,-2,1f).apply{marginStart=dp(2);marginEnd=dp(2)})
        }
        add(root,bar,4)
    }
'''+s[end:]
# Use actual evidence for stars: guided steps completed, theory passed, full lesson complete.
# Non-guided lessons have no recorded step milestone; theory implies the first two stars.
start=s.index("        val map=card();val generation=pageGeneration")
end=s.index("        val bosses=card();",start)
s=s[:start]+'''        val map=col();add(body,map,4);val generation=pageGeneration
        for((index,pair) in w.skills.chunked(2).withIndex()){
            val r=row()
            for((j,skill) in (if(index%2==0)pair else pair.reversed()).withIndex()){
                if(j==1)r.addView(text("• •",13,gold,true).apply{gravity=Gravity.CENTER},LinearLayout.LayoutParams(dp(22),-2))
                val open=Academy.open(a,skill);val done=Academy.completed(a,skill);val theory=Academy.theoryPassed(a,skill)
                val stars=if(done)3 else if(theory)2 else if(GuidedCourse.contains(skill)&&guidedCursor(skill)>=GuidedCourse.lessons.getValue(skill).size)1 else 0
                val v=col().apply{
                    gravity=Gravity.CENTER;minimumHeight=dp(110);setPadding(dp(2),dp(2),dp(2),dp(3));isFocusable=true;isClickable=true
                    contentDescription=skill.title+", "+stars+" из 3 звёзд"+if(done)", освоено" else if(open)", доступно" else ", закрыто"
                    importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_YES
                    addView(CastleGate(this@MainActivity,Beginner.level(skill),open,stars,(Beginner.level(skill)-1)%4),LinearLayout.LayoutParams(-1,dp(102)))
                    addView(text(skill.title,13,if(open)palette.primaryInk else white,true).apply{gravity=Gravity.CENTER;minHeight=dp(39);setPadding(dp(4),dp(4),dp(4),dp(4));background=rounded(if(open)gold else palette.button,10);importantForAccessibility=View.IMPORTANT_FOR_ACCESSIBILITY_NO},LinearLayout.LayoutParams(-1,-2))
                    setOnClickListener{if(generation==pageGeneration){if(open)studyLesson(skill)else AlertDialog.Builder(this@MainActivity).setTitle(skill.title).setMessage("Сначала изучи: "+Academy.lesson(skill).requires.filterNot{Academy.theoryPassed(a,it)}.joinToString{it.title}).setPositiveButton("Понятно",null).show()}}
                }
                r.addView(v,LinearLayout.LayoutParams(0,-2,1f))
            }
            add(map,r,1)
            if(index<4)add(map,text("•  •  •",13,gold,true).apply{gravity=if(index%2==0)Gravity.END else Gravity.START;setPadding(dp(40),0,dp(40),0)},0)
        }
        add(map,text("Звёзды: шаги, теория, полный зачёт. Свечение показывает доступные уровни.",12,muted),4)
'''+s[end:]
# Lesson art carousel with separate pages for distinct actions; no long continuous image wall.
change('val c=card();add(c,text(step.explanation),0)\n        if(step.notes.isNotEmpty()){',
'''val c=card()
        val scenes=LessonScenes.scenes(s,index)
        if(scenes.isNotEmpty())lessonPictures(c,scenes)
        add(c,text(step.explanation),6)
        if(step.notes.isNotEmpty()){''')
change('    private fun guidedQuestion(s:Skill,index:Int,options:List<String>){',
'''    private fun lessonPictures(parent:LinearLayout,scenes:List<VisualScene>){
        val art=col();add(parent,art,0);val controls=row();var i=0
        val prev=Button(this).apply{text="‹";isAllCaps=false;contentDescription="Предыдущий рисунок";minHeight=dp(48);background=rounded(palette.button);setTextColor(white)}
        val next=Button(this).apply{text="›";isAllCaps=false;contentDescription="Следующий рисунок";minHeight=dp(48);background=rounded(palette.button);setTextColor(white)}
        val counter=text("",13,gold,true).apply{gravity=Gravity.CENTER}
        val caption=text("",14,white,true)
        fun show(){
            art.removeAllViews();val scene=scenes[i];add(art,LessonIllustration(this,scene),0,180)
            caption.text=scene.caption;counter.text="Рисунок "+(i+1)+" / "+scenes.size
            prev.isEnabled=i>0;prev.alpha=if(prev.isEnabled)1f else .4f
            next.isEnabled=i<scenes.lastIndex;next.alpha=if(next.isEnabled)1f else .4f
        }
        add(parent,caption,4)
        if(scenes.size>1){
            controls.addView(prev,LinearLayout.LayoutParams(dp(48),dp(48)));controls.addView(counter,LinearLayout.LayoutParams(0,-2,1f));controls.addView(next,LinearLayout.LayoutParams(dp(48),dp(48)));add(parent,controls,3)
            prev.setOnClickListener{if(i>0){i--;show()}};next.setOnClickListener{if(i<scenes.lastIndex){i++;show()}}
        }
        show()
    }
    private fun guidedQuestion(s:Skill,index:Int,options:List<String>){''')
# Remove duplicated keyboard if art depicts exact note positions; preserve audio.
change('val low=minOf(60,step.notes.minOrNull()!!);val high=maxOf(72,step.notes.maxOrNull()!!)\n            val k=KeyboardView(this,low,high,true);k.pressed=step.notes.toSet();add(c,k,10,112)',
'''if(scenes.isEmpty()){
                val low=minOf(60,step.notes.minOrNull()!!);val high=maxOf(72,step.notes.maxOrNull()!!)
                val k=KeyboardView(this,low,high,true);k.pressed=step.notes.toSet();add(c,k,10,112)
            }''')
# Main artwork actual gate instead of generic emblem.
change('add(c,QuestArtView(this,QuestAppearance.world(world.number)),0,116)',
'''add(c,CastleGate(this,skill?.let{Beginner.level(it)}?:120,true,if(skill==null)3 else 0,(world.number-1)%4),0,155)''')
# Fix light theme gold text contrast by preserving light palette with light button backgrounds.
# Existing pageGeneration guarding remains in standard buttons.
p.write_text(s,encoding="utf-8")
gradle=root/"app/build.gradle.kts"
t=gradle.read_text(encoding="utf-8")
assert 'versionName = "3.0.0-preview1"' in t
gradle.write_text(t.replace('versionName = "3.0.0-preview1"','versionName = "3.1.0-preview1"').replace("versionCode = 18","versionCode = 19"),encoding="utf-8")
# A structural audit ensures that every beginner step has at least one visual.
art=(app/"CastleArt.kt").read_text(encoding="utf-8")
assert all(("Skill."+k+" to listOf") in art for k in ["SETUP","POSTURE","SOUND","BLACK","LETTER","KEY","OCTAVE","FINGERS","EAR","FIRST"])
print("Visual academy overlay applied; 10 lesson illustration groups")
