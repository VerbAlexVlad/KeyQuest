from pathlib import Path
import shutil
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

shutil.copyfile("overlays/v45/GuidedResume.kt",app/"GuidedResume.kt")
p=app/"Progress.kt"
patch(p,'    private val prefs=context.getSharedPreferences("keyquest_progress_v1",Context.MODE_PRIVATE)', '''    private val prefs=context.getSharedPreferences("keyquest_progress_v1",Context.MODE_PRIVATE)
    internal val guidedResume=GuidedResume(prefs,context.getSharedPreferences("guided_v3",Context.MODE_PRIVATE))''')
# Schema 2 extends the previous envelope. Read both versions; validate all
# entries before committing the same editor. Old backups intentionally have
# no resume data, so an empty marker prevents migration of unrelated positions.
patch(p,'.put("schema",1).put("data",data).toString(2)','.put("schema",2).put("data",data).toString(2)')
patch(p,'require(o.getString("format")=="keyquest-progress"&&o.getInt("schema")==1);val data=o.getJSONObject("data");val editor=prefs.edit().clear()', 'require(o.getString("format")=="keyquest-progress"&&o.getInt("schema") in 1..2);val data=o.getJSONObject("data");val editor=prefs.edit().clear().putString(GuidedResume.KEY,"{}")')
patch(p,'                k=="compositions"->{','''                k==GuidedResume.KEY->{require(o.getInt("schema")==2&&type=="string");val v=entry.getString("value");GuidedResume.validate(v);editor.putString(k,v)}
                k=="compositions"->{''')
patch(app/"MainActivity.kt",'    private fun guidedResumeStore()=GuidedResume(guidedPrefs())','    private fun guidedResumeStore()=progress.guidedResume')

# Update migration test to model a separate old preference file.
p=tests/"GuidedResumeTest.kt"
patch(p,'''        val prefs=context.getSharedPreferences("guided_resume_migration_test_v44",Context.MODE_PRIVATE)
        prefs.edit().clear().commit()
        try{
            prefs.edit().putInt(Skill.SETUP.name,2).commit()
            val store=GuidedResume(prefs)''','''        val prefs=context.getSharedPreferences("guided_resume_migration_test_v45",Context.MODE_PRIVATE)
        val legacy=context.getSharedPreferences("guided_resume_legacy_test_v45",Context.MODE_PRIVATE)
        prefs.edit().clear().commit()
        legacy.edit().clear().commit()
        try{
            legacy.edit().putInt(Skill.SETUP.name,2).commit()
            val store=GuidedResume(prefs,legacy)''')
patch(p,'''            assertEquals(2,store.cursor(Skill.SETUP))
        }finally{prefs.edit().clear().commit()}''','''            assertEquals(2,store.cursor(Skill.SETUP))
            store.finish(Skill.SETUP)
            assertFalse(GuidedResume(prefs,legacy).active(Skill.SETUP))
        }finally{prefs.edit().clear().commit();legacy.edit().clear().commit()}''')

p=tests/"ProgressInstrumentedTest.kt"
patch(p,'    @Test fun backupRoundTrip() {','''    @Test fun backupIncludesAllActiveLessonPositions(){
        for((skill,steps) in GuidedCourse.lessons)progress.guidedResume.save(skill,steps.size)
        progress.guidedResume.save(Skill.SETUP,0)
        val backup=progress.backup()
        assertEquals(2,JSONObject(backup).getInt("schema"))
        assertTrue(progress.restore("""{"format":"keyquest-progress","schema":1,"data":{}}"""))
        assertFalse(progress.guidedResume.active(Skill.SETUP))
        assertTrue(progress.restore(backup))
        val reopened=Progress(context)
        for((skill,steps) in GuidedCourse.lessons){
            assertTrue(reopened.guidedResume.active(skill))
            assertEquals(if(skill==Skill.SETUP)0 else steps.size,reopened.guidedResume.cursor(skill))
        }
    }
    @Test fun invalidResumeBackupDoesNotReplaceAnyProfileData(){
        assertTrue(progress.recordLab("Проверка","Экран",90))
        progress.guidedResume.save(Skill.SETUP,2)
        val backup=progress.backup()
        for(raw in listOf("""{"SETUP":-1}""","""{"SETUP":99}""","""{"UNKNOWN":0}""","""{"SETUP":"2"}""","""{"SETUP":1.5}""")){
            val invalid=JSONObject(backup)
            invalid.getJSONObject("data").getJSONObject(GuidedResume.KEY).put("value",raw)
            assertTrue(runCatching{progress.restore(invalid.toString())}.isFailure)
            assertEquals(1,Progress(context).sessions)
            assertEquals(2,Progress(context).guidedResume.cursor(Skill.SETUP))
        }
    }
    @Test fun backupRoundTrip() {''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.18-resume-guide"','versionName = "3.8.19-profile-backup"')
patch(gradle,"versionCode = 44","versionCode = 45")
print("Schema 2 backup: validated guided positions, one profile editor, schema 1 import.")
