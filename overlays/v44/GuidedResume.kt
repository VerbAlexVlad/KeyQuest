package ru.keyquest.app

import android.content.SharedPreferences
import ru.keyquest.core.GuidedCourse
import ru.keyquest.core.Skill

/** Local lesson position, separate from theory/practical credit. */
internal class GuidedResume(private val prefs:SharedPreferences) {
    private fun marker(s:Skill)="active_"+s.name
    private fun size(s:Skill)=GuidedCourse.lessons.getValue(s).size
    fun cursor(s:Skill)=prefs.getInt(s.name,0).coerceIn(0,size(s))
    // Old installations stored only the integer cursor. A nonzero value is resumable.
    fun active(s:Skill)=prefs.getBoolean(marker(s),cursor(s)>0)
    fun save(s:Skill,n:Int){
        prefs.edit().putInt(s.name,n.coerceIn(0,size(s))).putBoolean(marker(s),true).apply()
    }
    fun finish(s:Skill){
        prefs.edit().putInt(s.name,0).putBoolean(marker(s),false).apply()
    }
}
