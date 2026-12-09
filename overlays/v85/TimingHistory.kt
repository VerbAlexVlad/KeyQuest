package ru.keyquest.app

import android.content.SharedPreferences
import org.json.JSONArray
import org.json.JSONObject
import ru.keyquest.core.Input
import ru.keyquest.core.Practice
import ru.keyquest.core.TimingReport

/** Only summary scores; no raw MIDI, new credit or change to the academy model. */
class TimingHistory(private val prefs:SharedPreferences) {
    enum class Family { RHYTHM, READING, DUO }
    enum class Mode { GUIDED, NO_GUIDE, QUIET, RIGHT, LEFT, BOTH }
    data class Series(val family:Family,val exercise:String,val practice:Practice?,val source:Input,val bpm:Int,val mode:Mode){
        init{
            require(exercise.isNotBlank()&&exercise.length<=160&&bpm in 1..300)
            require(if(family==Family.DUO)source==Input.MIDI&&mode in setOf(Mode.RIGHT,Mode.LEFT,Mode.BOTH)
                else mode in setOf(Mode.GUIDED,Mode.NO_GUIDE,Mode.QUIET))
            require(family!=Family.READING||practice!=null)
        }
    }
    data class Attempt(val total:Int,val pitch:Int,val rhythm:Int,val hold:Int,val evidence:Int){
        init{require(values().all{it in 0..100})}
        fun values()=listOf(total,pitch,rhythm,hold,evidence)
        fun metrics()=listOf(
            PracticeReport.Metric("Точность нот",pitch,"Сверь клавиши с партитурой."),
            PracticeReport.Metric("Ритм",rhythm,"Повтори ритм под метроном."),
            PracticeReport.Metric("Удержание клавиш",hold,"Сверь длительности.")
        )
        companion object{
            fun from(r:TimingReport,evidence:Int=minOf(r.pitchPercent,r.rhythmPercent,r.durationPercent))=
                Attempt(r.score,r.pitchPercent,r.rhythmPercent,r.durationPercent,evidence)
        }
    }
    data class Comparison(val previous:Attempt?,val recent:List<Attempt>)
    companion object{
        const val KEY="timing_history_v1"
        const val SERIES_LIMIT=80
        const val ATTEMPT_LIMIT=20
        private fun decode(raw:String):LinkedHashMap<Series,List<Attempt>>{
            require(raw.length<=150000)
            val root=JSONArray(raw)
            require(root.length()<=SERIES_LIMIT)
            val data=linkedMapOf<Series,List<Attempt>>()
            for(i in 0 until root.length()){
                val row=root.getJSONObject(i)
                val bpm=row.get("bpm")
                require(bpm is Int)
                val key=Series(Family.valueOf(row.getString("family")),row.getString("exercise"),
                    if(row.isNull("practice"))null else Practice.valueOf(row.getString("practice")),
                    Input.valueOf(row.getString("source")),bpm,Mode.valueOf(row.getString("mode")))
                require(key !in data)
                val attempts=row.getJSONArray("attempts")
                require(attempts.length() in 1..ATTEMPT_LIMIT)
                data[key]=List(attempts.length()){j->
                    val scores=attempts.getJSONArray(j)
                    require(scores.length()==5)
                    val v=List(5){k->val x=scores.get(k);require(x is Int);x}
                    Attempt(v[0],v[1],v[2],v[3],v[4])
                }
            }
            return data
        }
        fun validate(raw:String){decode(raw)}
        private fun encode(data:Map<Series,List<Attempt>>):String{
            val rows=JSONArray()
            data.forEach{(key,attempts)->
                val scores=JSONArray()
                attempts.forEach{scores.put(JSONArray(it.values()))}
                rows.put(JSONObject().put("family",key.family.name).put("exercise",key.exercise)
                    .put("practice",key.practice?.name?:JSONObject.NULL).put("source",key.source.name)
                    .put("bpm",key.bpm).put("mode",key.mode.name).put("attempts",scores))
            }
            return rows.toString()
        }
    }
    private fun read()=decode(prefs.getString(KEY,"[]")?:"[]")
    fun latest():Map<Series,Attempt> = read().mapValues{it.value.last()}
    fun attempts(key:Series):List<Attempt> = read()[key].orEmpty()
    fun record(key:Series,value:Attempt):Comparison?{
        val data=read()
        val previous=data.remove(key).orEmpty()
        val recent=(previous+value).takeLast(ATTEMPT_LIMIT)
        data[key]=recent
        while(data.size>SERIES_LIMIT)data.remove(data.keys.first())
        val raw=encode(data)
        validate(raw)
        return if(prefs.edit().putString(KEY,raw).commit())Comparison(previous.lastOrNull(),recent)else null
    }
}
