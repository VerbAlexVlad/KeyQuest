package ru.keyquest.app

import android.content.Context
import org.json.JSONObject

/** Device-local marks. A completed fragment is a completed practice session,
 * not a claim that the whole piece has been mastered. */
internal class LibraryMarks(context:Context){
    private val prefs=context.getSharedPreferences("repertoire_marks_v1",Context.MODE_PRIVATE)
    private fun key(source:String)=source.substringBefore("#part=")
    fun favorites():Set<String> = prefs.getStringSet("favorites",emptySet())?.toSet().orEmpty()
    fun toggle(source:String):Boolean{
        val k=key(source)
        val all=favorites().toMutableSet()
        val added=if(k in all){all.remove(k);false}else{all.add(k);true}
        prefs.edit().putStringSet("favorites",all).apply()
        return added
    }
    private fun values(name:String):Map<String,Long>{
        val obj=runCatching{JSONObject(prefs.getString(name,"{}")?:"{}")}.getOrElse{JSONObject()}
        return obj.keys().asSequence().associateWith{obj.optLong(it,0L)}.filterValues{it>0}
    }
    fun recent():Map<String,Long> = values("recent")
    fun completions():Map<String,Long> = values("completions")
    private fun write(name:String,values:Map<String,Long>){
        val obj=JSONObject()
        values.forEach{(k,v)->obj.put(k,v)}
        prefs.edit().putString(name,obj.toString()).apply()
    }
    fun record(source:String){
        val k=key(source)
        val all=(recent()+(k to System.currentTimeMillis())).entries.sortedByDescending{it.value}
            .take(100).associate{it.key to it.value}
        write("recent",all)
    }
    fun complete(source:String){
        val k=key(source)
        val all=completions()
        write("completions",all+(k to ((all[k]?:0L)+1L)))
        record(source)
    }
}
