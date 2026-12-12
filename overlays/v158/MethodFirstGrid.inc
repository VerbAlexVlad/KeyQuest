    private fun method001Intro(){
        methodCourseRememberLesson("001")
        routedPage({method001Intro()},false,"method001Intro","Первый урок","KEY QUEST")
        val c=card()
        val data=method001Data()
        val screens=method001Objects(data.getJSONArray("screens"))
        val done=screens.indices.count{methodStageDone("001",it)}
        add(c,method001Plain("Этапы · "+done+"/"+screens.size,17f),4)
        bar(c,done,screens.size)
        val current=screens.indices.firstOrNull{!methodStageDone("001",it)}?:0
        button(c,"Начать / продолжить",true){method001OpenStage(current)}
        val grid=col();add(c,grid,4)
        for((index,s) in screens.withIndex()){
            methodStageTile(grid,index+1,s.getString("title"),methodStageDone("001",index),methodStageBlocker("001",index)<0,"method-screen-"+index){method001OpenStage(index)}
        }
        button(c,"В миры"){home()}
        if(!methodCourseUiFixture){val hint=methodHandsHint(c,"Нажми любую клавишу, чтобы начать этап "+(current+1)){method001OpenStage(current)};methodHandsInstall({true}){hint.performClick()}}
    }
