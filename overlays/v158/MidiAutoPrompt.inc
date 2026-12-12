    private val methodMidiPromptHandler=android.os.Handler(android.os.Looper.getMainLooper())
    private var methodMidiForeground=false
    private var methodMidiSeen=emptySet<Int>()
    private var methodMidiDialog:android.app.AlertDialog?=null
    private val methodMidiPrompt=object:Runnable{
        override fun run(){
            if(!methodMidiForeground||isFinishing||isDestroyed)return
            val devices=midi.devices
            val ids=devices.map{it.id}.toSet()
            methodMidiSeen=methodMidiSeen.intersect(ids)
            if(ids.isEmpty()){
                methodMidiDialog?.dismiss();methodMidiDialog=null;return
            }
            if(methodMidiDialog?.isShowing==true)return
            val fresh=ru.keyquest.core.MethodCourseLogic.newMidiDevices(methodMidiSeen,ids)
            if(fresh.isEmpty())return
            if(!hasWindowFocus()||midi.ready&&methodHandsGeneration==pageGeneration&&methodHandsIdle?.invoke()==false){
                methodMidiPromptHandler.postDelayed(this,350);return
            }
            val ports=devices.flatMap{info->(0 until info.outputPortCount).map{info to it}}
            if(ports.isEmpty())return
            val labels=ports.map{(info,port)->midi.name(info)+(if(info.outputPortCount>1)" · выход "+(port+1) else "")+(if(midi.ready&&midi.connectedId==info.id)" · подключено" else "")}
            methodMidiSeen=ids
            val dialog=android.app.AlertDialog.Builder(this@MainActivity)
                .setTitle("Обнаружен MIDI-инструмент")
                .setItems(labels.toTypedArray()){_,index->
                    val (info,port)=ports[index]
                    if(midi.devices.any{it.id==info.id})midi.connect(info,port)
                    else {methodMidiSeen=methodMidiSeen-info.id;methodMidiSchedule()}
                }
                .setNegativeButton("Позже",null)
                .create()
            dialog.setOnDismissListener{
                if(methodMidiDialog===dialog)methodMidiDialog=null
                methodMidiSchedule()
            }
            methodMidiDialog=dialog;dialog.show()
        }
    }
    private fun methodMidiSchedule(){
        if(!methodMidiForeground)return
        methodMidiPromptHandler.removeCallbacks(methodMidiPrompt)
        methodMidiPromptHandler.postDelayed(methodMidiPrompt,250)
    }
    private fun methodMidiStart(){
        methodMidiForeground=true;methodMidiSeen=emptySet();methodMidiSchedule()
    }
    private fun methodMidiStop(){
        methodMidiForeground=false;methodMidiPromptHandler.removeCallbacks(methodMidiPrompt)
        methodMidiDialog?.dismiss();methodMidiDialog=null
    }
