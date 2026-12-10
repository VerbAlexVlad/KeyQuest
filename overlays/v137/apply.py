from pathlib import Path
import shutil,re
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
core=root/"core/src/main/kotlin/ru/keyquest/core"
tests=root/"app/src/androidTest/java/ru/keyquest/app"
def patch(p,old,new,count=1):
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==count,(str(p),old[:150],s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
for name in ["MusicTerms.kt","NavigationTrail.kt"]:
    shutil.copyfile("overlays/v137/"+name,core/name)
for name in ["MusicTermLinks.kt","LibraryMarks.kt"]:
    shutil.copyfile("overlays/v137/"+name,app/name)
shutil.copyfile("overlays/v137/GlossaryNavigationTest.kt",tests/"GlossaryNavigationTest.kt")
p=app/"MainActivity.kt"
# Use restorable route factories for normal screens, never re-run result
# recording or active attempts simply because Android Back was pressed.
s=p.read_text(encoding="utf-8")
member=re.compile(r'(?m)^    (?:(?:private|public|internal|override|final|open|suspend)\s+)*fun\s+([A-Za-z_]\w*)\s*\(')
def params_end(source,start):
    depth=1
    quote=None
    escaped=False
    for i in range(start,len(source)):
        ch=source[i]
        if quote:
            if escaped:escaped=False
            elif ch=="\\":escaped=True
            elif ch==quote:quote=None
            continue
        if ch in "\"'":quote=ch;continue
        if ch=="(":depth+=1
        if ch==")":
            depth-=1
            if depth==0:return i
    raise ValueError("unclosed function signature")
def parameter_names(signature):
    if not signature.strip():return []
    chunks=[];start=0;stack=[];quote=None;escaped=False
    pairs={")":"(","]":"[","}":"{",">":"<"}
    for i,ch in enumerate(signature):
        if quote:
            if escaped:escaped=False
            elif ch=="\\":escaped=True
            elif ch==quote:quote=None
            continue
        if ch in "\"'":quote=ch;continue
        if ch in "([{<":stack.append(ch)
        elif ch in ")]}>":
            if ch==">" and i>0 and signature[i-1]=="-":continue
            if stack and stack[-1]==pairs[ch]:stack.pop()
        elif ch=="," and not stack:
            chunks.append(signature[start:i]);start=i+1
    chunks.append(signature[start:])
    result=[]
    for chunk in chunks:
        m=re.match(r'\s*(?:crossinline\s+|noinline\s+)?([A-Za-z_]\w*)\s*:',chunk)
        if not m:return None
        result.append(m.group(1))
    return result
stable_exact={"worldDetail","profileTab","practiceTab","gameProfile","skillProfile",
    "trophyWorld","battleHistory","repertoire","diagnostics","studyLesson",
    "guidedStart","guidedExplain","guidedSummary","theory","glossary","dailyPlan",
    "appearanceMenu","backupMenu","barBuilder","metronome","bassLesson","durationLesson",
    "casioGuideDetail","casioGuides","casioStyles","casioChordModes","casioPanel",
    "casioTroubleshooting","illustratedBattleIntro","battleIntro","patternDetail",
    "duoDetail","sightPreview","academyHome","gameHome","home"}
# Active screens are not pushed onto the replayable stack. Returning from a
# question/result goes to the most recent stable reading/menu page instead.
unsafe=re.compile(r'(result|finish|complete|round|attempt|run$|quiz|exam|test$|check$|record|loading|battleTheory|battleMidi|battleBetween|finalPhase|earPick|guidedRecall|guidedApply|guidedPractice|guidedAnswer|guidedQuestion|studyRound|beginStudy|studyQuestion|studyAnswer|nextQuestion|question|guidedTask|guidedAction|harmonyBattle|duoBattle|expressionBattle|calibrationTap|openRepertoireScore|loadRepertoire)',re.I)
nonreading=re.compile(r'(?:home|tab|profile|troph|achiev|award|reward|history|stats|settings|appearance|backup|diagnostic|repertoire|world|guidedStart|progress|graduation)',re.I)
# Member ranges are limited to the following member declaration. Only literal
# screen calls within the member's body are rewritten. The report lists each
# discovered route and excluded attempt for review.
members=list(member.finditer(s));edits=[];report=[]
for i,m in enumerate(members):
    name=m.group(1)
    if name=="page":continue
    end=params_end(s,m.end())
    stop=members[i+1].start() if i+1<len(members) else len(s)
    segment=s[end+1:stop]
    calls=list(re.finditer(r'(?<![\w.])page\s*\(\s*"([A-Za-z0-9_]+)"',segment))
    if not calls:continue
    names=parameter_names(s[m.end():end])
    for call in calls:
        screen=call.group(1)
        prefix=segment[:call.start()]
        sideeffect=bool(re.search(r'\bprogress\.(?:record\w*|reset\w*|import\w*|award\w*)\s*\(',prefix))
        eligible=names is not None and not sideeffect and (name in stable_exact or not (unsafe.search(name) or unsafe.search(screen)))
        # A page call after the first page in the same function can be an
        # inner callback. Keep it transient instead of replaying an outer action.
        eligible=eligible and call is calls[0]
        if eligible:
            start=end+1+call.start()
            paren=s.index("(",start)
            reading=not bool(nonreading.search(name) or nonreading.search(screen))
            if name in {"guidedExplain","theory","studyLesson","glossary"}:reading=True
            expression="routedPage({ "+name+"("+",".join(names)+") },"+str(reading).lower()+","
            edits.append((start,paren+1,expression))
            report.append((name,screen,"READING" if reading else "ROUTE"))
        else:report.append((name,screen,"TRANSIENT"))
for start,end,replacement in reversed(edits):
    s=s[:start]+replacement+s[end:]
required={"profileTab","worldDetail","guidedExplain","guidedStart","repertoire","practiceTab","skillProfile","gameProfile"}
covered={name for name,screen,status in report if status!="TRANSIENT"}
assert required<=covered,("Missing routes",required-covered,report)
report_path=Path("course-audit")
report_path.mkdir(exist_ok=True)
(report_path/"43-navigation-routes.tsv").write_text("function\tscreen\tkind\n"+"\n".join("\t".join(row) for row in report)+"\n",encoding="utf-8")
print("NAVIGATION ROUTES:",len(edits),"restorable;",sum(row[2]=="READING" for row in report),"reading screens")
# The original page implementation is the single transition point, and all
# existing stopLab / generation / orientation safeguards remain intact.
m=re.search(r'(?m)^    private fun page\s*\(name:String,title:String,subtitle:String\s*=\s*""\)\s*\{',s)
assert m,"page signature"
s=s[:m.start()]+Path("overlays/v137/NavigationMethods.inc").read_text(encoding="utf-8")+"\n"+s[m.start():m.end()]+"\n        rememberNavigation(name,title)"+s[m.end():]
m=re.search(r'(?m)^    private fun text\(s:String,[^\n]*?=TextView\(this\)\.apply\s*\{',s)
assert m,"text helper signature"
line_end=s.index("\n",m.end())
text_assignment=re.search(r'\btext\s*=\s*s\s*;',s[m.end():line_end])
assert text_assignment,"text helper assignment"
at=m.end()+text_assignment.end()
s=s[:at]+" linkMusicTerms(this,s);"+s[at:]
s,count=re.subn(r'\s*if\(screen=="repertoirePlay"\)\{repertoire\(\);return\}\s*',"\n        ",s,count=1)
assert count==1,"old player back"
old='if(screen=="home"||screen=="world")super.onBackPressed() else requestHome()'
assert s.count(old)==1,"old back fallback"
s=s.replace(old,'if(navigationBack())return\n        '+old)
p.write_text(s,encoding="utf-8")
# Same custom game dialog and typography as a locked level, without the lock.
patch(p,'private fun campaignHint(title:String,message:String,completed:Boolean){',
    'private fun campaignHint(title:String,message:String,completed:Boolean,termDefinition:Boolean=false){')
patch(p,'tag="campaign-hint"','tag=if(termDefinition)"music-term-dialog" else "campaign-hint"')
patch(p,'add(frame,RoyalHintIcon(this,completed),0,60)','if(!termDefinition)add(frame,RoyalHintIcon(this,completed),0,60)')
patch(p,'if(completed)"ИСПЫТАНИЕ ПРОЙДЕНО" else "ЭТАП ЗАКРЫТ"',
    'if(termDefinition)"МУЗЫКАЛЬНЫЙ СЛОВАРЬ" else if(completed)"ИСПЫТАНИЕ ПРОЙДЕНО" else "ЭТАП ЗАКРЫТ"')
patch(p,'tag="campaign-hint-ok"','tag=if(termDefinition)"music-term-ok" else "campaign-hint-ok"')
patch(p,'Academy.glossary.toSortedMap()','ru.keyquest.core.MusicTerms.definitions.toSortedMap()')
# Keep existing two right-side controls. The star lives in the text column.
patch(p,'    private var repertoirePage=0','''    private var repertoirePage=0
    private val libraryMarks by lazy{LibraryMarks(this)}
    private var libraryFavoritesOnly=false
    private var libraryRecentOnly=false
    private var libraryCompatibleOnly=false''')
patch(p,'        var compatibleOnly=false','        var compatibleOnly=libraryCompatibleOnly')
patch(p,'            tag="repertoire-compatible-filter"','            tag="repertoire-compatible-filter"\n            isChecked=libraryCompatibleOnly')
patch(p,'''        val indexed=all.map{e->e to normalize(e.title+" "+e.composer+" "+e.collection)}''','''        fun libraryFilter(label:String,selected:Boolean,tagName:String)=android.widget.CheckBox(this).apply{
            text=label;setTextColor(white);isChecked=selected;tag=tagName
            body.addView(this,body.indexOfChild(list),LinearLayout.LayoutParams(-1,-2))
        }
        val favoritesFilter=libraryFilter("Избранное",libraryFavoritesOnly,"repertoire-favorites-filter")
        val recentFilter=libraryFilter("Недавние",libraryRecentOnly,"repertoire-recent-filter")
        val indexed=all.map{e->e to normalize(e.title+" "+e.composer+" "+e.collection)}''')
s=p.read_text(encoding="utf-8")
m=re.search(r'(?m)^            val found=if\(compatibleOnly\)[^\n]+',s)
assert m,"compatible result filter"
old=m.group(0)
new=old.replace("val found=","val compatible=",1)+'''
            val favorites=libraryMarks.favorites()
            val recent=libraryMarks.recent()
            val completions=libraryMarks.completions()
            val scoped=compatible.filter{(!libraryFavoritesOnly||it.url in favorites)&&(!libraryRecentOnly||it.url in recent)}
            val found=if(libraryRecentOnly)scoped.sortedByDescending{recent[it.url]?:0L} else scoped'''
s=s[:m.start()]+new+s[m.end():]
p.write_text(s,encoding="utf-8")
patch(p,'''                add(info,text(entry.composer+" · "+entry.collection,13,muted),3)''','''                add(info,text(entry.composer+" · "+entry.collection,13,muted),3)
                val favorite=text(if(entry.url in favorites)"★ Избранное" else "☆ В избранное",13,
                    if(entry.url in favorites)gold else muted,true).apply{
                    tag="repertoire-favorite"
                    minHeight=dp(34);gravity=Gravity.CENTER_VERTICAL
                    contentDescription="Избранное: "+entry.title
                    setOnClickListener{
                        val added=libraryMarks.toggle(entry.url)
                        if(libraryFavoritesOnly)render()
                        else{
                            text=if(added)"★ Избранное" else "☆ В избранное"
                            setTextColor(if(added)gold else muted)
                        }
                    }
                }
                add(info,favorite,1)
                val completedCount=completions[entry.url]?:0L
                if(completedCount>0)add(info,text("Завершено тренировок: "+completedCount,12,green),2)''')
patch(p,'''            compatibleOnly=selected;repertoirePage=0;render()
        }''','''            compatibleOnly=selected;libraryCompatibleOnly=selected;repertoirePage=0;render()
        }
        favoritesFilter.setOnCheckedChangeListener{_,selected->
            libraryFavoritesOnly=selected;repertoirePage=0;render()
        }
        recentFilter.setOnCheckedChangeListener{_,selected->
            libraryRecentOnly=selected;repertoirePage=0;render()
        }''')
patch(p,'    private fun openRepertoireScore(score:RepertoireScore){','    private fun openRepertoireScore(score:RepertoireScore){\n        libraryMarks.record(score.source)')
patch(p,'if(list.valid(token)){stopLab();list.play(token,score)}',
    'if(list.valid(token)){stopLab();libraryMarks.record(entry.url);list.play(token,score)}')
p=app/"RepertoirePlayer.kt"
patch(p,'phase=Phase.COMPLETE;completed=true','phase=Phase.COMPLETE;completed=true\n            LibraryMarks(context).complete(score.source)')
p=root/"tests/CoreTest.kt"
patch(p,"    auditRepertoireFragments { condition,message -> ok(condition,message) }",
    "    auditRepertoireFragments { condition,message -> ok(condition,message) }\n    auditMusicTermsAndNavigation { condition,message -> ok(condition,message) }")
with p.open("a",encoding="utf-8") as f:
    f.write(Path("overlays/v137/GlossaryNavigationAudit.inc").read_text(encoding="utf-8"))
p=root/"app/build.gradle.kts"
patch(p,'versionName = "3.8.112-floating-panel"','versionName = "3.8.113-glossary-navigation"')
patch(p,"versionCode = 138","versionCode = 139")
print("3.8.113: contextual glossary, restorable navigation trail, favourites and recent practice.")
