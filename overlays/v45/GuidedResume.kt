package ru.keyquest.app

import android.content.SharedPreferences
import org.json.JSONObject
import ru.keyquest.core.GuidedCourse
import ru.keyquest.core.Skill

/** Active lesson positions share the profile preference file and its backup transaction. */
internal class GuidedResume(private val prefs:SharedPreferences,legacy:SharedPreferences?=null) {
    companion object {
        const val KEY="guided_resume"
        fun validate(raw:String):Map<Skill,Int>{
            val json=JSONObject(raw)
            val result=linkedMapOf<Skill,Int>()
            for(key in json.keys().asSequence()){
                val skill=Skill.valueOf(key)
                val steps=GuidedCourse.lessons[skill]?:error("Неизвестный урок: "+key)
                val value=json.get(key)
                require(value is Int && value in 0..steps.size){"Недопустимый шаг: "+key}
                result[skill]=value
            }
            return result
        }
        private fun encode(positions:Map<Skill,Int>):String {
            val json=JSONObject()
            for((skill,index) in positions)json.put(skill.name,index)
            return json.toString()
        }
    }
    init {
        // A stored empty object is a deliberate empty profile, not a migration trigger.
        if(!prefs.contains(KEY)){
            val positions=linkedMapOf<Skill,Int>()
            if(legacy!=null)for((skill,steps) in GuidedCourse.lessons){
                val cursor=legacy.getInt(skill.name,0).coerceIn(0,steps.size)
                if(legacy.getBoolean("active_"+skill.name,cursor>0))positions[skill]=cursor
            }
            prefs.edit().putString(KEY,encode(positions)).apply()
        }
    }
    private fun read()=validate(prefs.getString(KEY,"{}")?:"{}")
    fun cursor(s:Skill)=read()[s]?:0
    fun active(s:Skill)=s in read()
    fun save(s:Skill,n:Int){
        val size=GuidedCourse.lessons.getValue(s).size
        prefs.edit().putString(KEY,encode(read()+(s to n.coerceIn(0,size)))).apply()
    }
    fun finish(s:Skill){
        prefs.edit().putString(KEY,encode(read()-s)).apply()
    }
}
