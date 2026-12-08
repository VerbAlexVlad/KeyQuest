from pathlib import Path
root = Path("KeyQuest-v2.0")
app = root / "app/src/main/java/ru/keyquest/app"

def replace(path, old, new):
    s = path.read_text(encoding="utf-8")
    assert s.count(old) == 1, (str(path), old, s.count(old))
    path.write_text(s.replace(old, new), encoding="utf-8")

# Schema-1 used to reject guided exam IDs stored in Mastery.errors.
# Accept both banks, preserving previously saved profiles.
replace(app / "AcademyCodec.kt",
        'val ids=Academy.bank(s).map{it.id}.toSet()',
        'val ids=(Academy.bank(s)+GuidedCourse.bank(s)).map{it.id}.toSet()')

test = root / "app/src/androidTest/java/ru/keyquest/app/ProgressInstrumentedTest.kt"
replace(test, '    @Test fun backupRoundTrip() {', '''    @Test fun guidedWrongAnswerSurvivesReopeningAndRetry() {
        val skill=Skill.SETUP
        val items=GuidedCourse.exam(skill,kotlin.random.Random(42))
        assertTrue(items.isNotEmpty())
        val first=items.first()
        assertTrue(first.id.startsWith("guided_"))
        assertFalse(Academy.bank(skill).any{it.id==first.id})
        val answers=items.mapIndexed{i,q->if(i==0)q.options.first{it!=q.answer}else q.answer}
        assertTrue(progress.recordStudy(skill,items,answers,1000L,false))
        val reopened=Progress(context)
        val failed=reopened.academy
        assertEquals(1,failed.mastery.getValue(skill).errors[first.id] ?: -1)
        assertEquals(1,failed.history.size)
        assertFalse(Academy.theoryPassed(failed,skill))
        val backup=reopened.backup()
        assertTrue(reopened.restore(backup))
        val retry=GuidedCourse.exam(skill,kotlin.random.Random(43))
        assertTrue(Progress(context).recordStudy(skill,retry,retry.map{it.answer},1200L,false))
        val passed=Progress(context).academy
        assertTrue(Academy.theoryPassed(passed,skill))
        assertEquals(2,passed.history.size)
        assertEquals(2,passed.mastery.getValue(skill).attempts)
        assertEquals(100,passed.mastery.getValue(skill).lastScore)
    }
    @Test fun codecAcceptsGuidedAndLegacyErrorsAcrossAllGuidedLessons() {
        for(skill in GuidedCourse.lessons.keys){
            val guided=GuidedCourse.bank(skill).first()
            val legacy=Academy.bank(skill).first()
            val errors=mapOf(guided.id to 2,legacy.id to 3)
            val state=AcademyState(mastery=mapOf(skill to Mastery(errors=errors)))
            assertEquals(state,AcademyCodec.decode(AcademyCodec.encode(state)))
        }
    }
    @Test fun codecStillRejectsUnknownErrorIds() {
        val state=AcademyState(mastery=mapOf(Skill.SETUP to Mastery(errors=mapOf("unknown_question_id" to 1))))
        assertTrue(runCatching{AcademyCodec.decode(AcademyCodec.encode(state))}.isFailure)
    }
    @Test fun backupRoundTrip() {''')

gradle = root / "app/build.gradle.kts"
s = gradle.read_text(encoding="utf-8")
if 'versionName = "3.8.9-art-batch07"' in s:
    replace(gradle, 'versionName = "3.8.9-art-batch07"', 'versionName = "3.8.10-art-batch07-hotfix"')
    replace(gradle, "versionCode = 35", "versionCode = 36")
else:
    replace(gradle, 'versionName = "3.8.8-art-fixB"', 'versionName = "3.8.10-hotfix"')
    replace(gradle, "versionCode = 34", "versionCode = 36")
print("Hotfix: profile accepts guided and legacy question IDs; regression tests added.")
