package ru.keyquest.app

import android.content.SharedPreferences
import org.json.JSONArray
import org.json.JSONObject
import ru.keyquest.core.Practice
import ru.keyquest.core.ExpressionTraining

/** Local diagnostic history. No MIDI data or additional credit is recorded. */
class PracticeHistory(private val prefs:SharedPreferences){
    data class Attempt(val total:Int,val pitch:Int,val rhythm:Int,val hold:Int,val expressive:Int,val pedal:Int){
        init{require(values().all{it in 0..100})}
        fun values()=listOf(total,pitch,rhythm,hold,expressive,pedal)
    }
    data class Comparison(val previous:Attempt?,val recent:List<Attempt>){
        val best:Int get()=recent.maxOf{it.total}
    }
    companion object{
        const val KEY="practice_history_v1"
        const val LIMIT=30
        private fun decode(raw:String):Map<Practice,List<Attempt>>{
            require(raw.length<=60000)
            val root=JSONObject(raw)
            return root.keys().asSequence().associate{key->
                val p=Practice.valueOf(key)
                require(p in ExpressionTraining.practices)
                val entries=root.getJSONArray(key)
                require(entries.length() in 1..LIMIT)
                p to List(entries.length()){i->
                    val row=entries.getJSONArray(i)
                    require(row.length()==6)
                    val v=List(6){j->
                        val n=row.get(j)
                        require(n is Int&&n in 0..100)
                        n
                    }
                    Attempt(v[0],v[1],v[2],v[3],v[4],v[5])
                }
            }
        }
        fun validate(raw:String){decode(raw)}
        private fun encode(data:Map<Practice,List<Attempt>>):String{
            val root=JSONObject()
            for((p,attempts) in data){
                val rows=JSONArray()
                attempts.forEach{rows.put(JSONArray(it.values()))}
                root.put(p.name,rows)
            }
            return root.toString()
        }
    }
    private fun read()=decode(prefs.getString(KEY,"{}")?:"{}")
    fun attempts(p:Practice):List<Attempt> = read()[p].orEmpty()
    fun record(p:Practice,attempt:Attempt):Comparison?{
        require(p in ExpressionTraining.practices)
        val data=read()
        val previous=data[p].orEmpty()
        val recent=(previous+attempt).takeLast(LIMIT)
        val ok=prefs.edit().putString(KEY,encode(data+(p to recent))).commit()
        return if(ok)Comparison(previous.lastOrNull(),recent)else null
    }
}
