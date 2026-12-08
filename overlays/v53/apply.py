from pathlib import Path
root=Path("KeyQuest-v2.0")
app=root/"app/src/main/java/ru/keyquest/app"
tests=root/"app/src/androidTest/java/ru/keyquest/app"

def patch(path,old,new):
    s=path.read_text(encoding="utf-8")
    assert s.count(old)==1,(str(path),old[:150],s.count(old))
    path.write_text(s.replace(old,new),encoding="utf-8")

p=app/"MainActivity.kt"
patch(p,'        button(body,"Дополнительные материалы"){extraTab()}','''        button(body,"Центр диагностики"){qaCenter()}
        button(body,"Дополнительные материалы"){extraTab()}''')
patch(p,'    private fun extraTab(){','''    private fun qaCenter(){
        page("qaCenter","Центр диагностики","Ручная проверка функций · без автоматического зачёта")
        val version=packageManager.getPackageInfo(packageName,0).versionName?:"unknown"
        val prefs=getSharedPreferences("qa_checks_"+version,MODE_PRIVATE)
        val checks=listOf(
            Triple("Обновление приложения","Установи новую версию поверх старой. Проверь сохранённый прогресс.",""),
            Triple("USB-MIDI","Подключи Casio и проверь состояние соединения.","midi"),
            Triple("Одиночные ноты","Сыграй требуемую ноту в тренажёре клавиатуры Casio.","notes"),
            Triple("Повтор клавиши","Нажми клавишу, отпусти и нажми снова. Удержание не должно засчитываться повторно.","notes"),
            Triple("Аккорды","В лаборатории выбери упражнение на аккорды; сыграй верный и неверный варианты.","lab"),
            Triple("Длительность","Сравни правильное удержание ноты и слишком короткое нажатие.","lab"),
            Triple("Ритм","Сравни точную игру и игру с опозданием в доступных темпах.","lab"),
            Triple("Сустейн","Нажми и отпусти педаль. Проверь оба события в MIDI-диагностике.","midi"),
            Triple("Переподключение","Отключи USB в упражнении, подключи снова и проверь ввод.","midi"),
            Triple("Повтор теста","Допусти ошибку в уроке, вернись к объяснению, повтори тест и открой результат.","course"),
            Triple("Сохранение прогресса","Запомни результат урока, перезапусти приложение и сравни.",""),
            Triple("Резервная копия","Экспортируй копию, затем импортируй её. Проверь прогресс. Не удаляй приложение.","backup")
        )
        val top=card();add(top,text("Проверки версии "+version,18,gold,true),0)
        val summary=text("",15);add(top,summary)
        fun status(i:Int)=prefs.getInt("check_"+i,0).coerceIn(0,2)
        fun label(i:Int)=when(status(i)){1->"Работает";2->"Ошибка";else->"Не проверено"}
        fun report()=buildString{
            append("KeyQuest "+version+" · ручная диагностика")
            checks.forEachIndexed{i,item->append("\\n"+item.first+": "+label(i))}
        }
        fun refresh(){
            val passed=checks.indices.count{status(it)==1}
            val failed=checks.indices.count{status(it)==2}
            summary.text="Работает: "+passed+" / "+checks.size+" · Ошибок: "+failed+" · Не проверено: "+(checks.size-passed-failed)
        }
        refresh()
        add(top,text("Отметки сохраняются отдельно для каждой версии. Они не подтверждают прохождение уроков.",13,muted))
        button(top,"Скопировать результаты"){
            (getSystemService(android.content.Context.CLIPBOARD_SERVICE) as android.content.ClipboardManager).setPrimaryClip(android.content.ClipData.newPlainText("KeyQuest QA",report()))
            Toast.makeText(this,"Результаты скопированы",Toast.LENGTH_SHORT).show()
        }
        checks.forEachIndexed{i,item->
            val c=card();add(c,text((i+1).toString()+". "+item.first,18,gold,true),0)
            add(c,text(item.second,14))
            val state=text(label(i),15);add(c,state)
            fun mark(value:Int){prefs.edit().putInt("check_"+i,value).apply();state.text=label(i);refresh()}
            button(c,"Работает: "+item.first){mark(1)}
            button(c,"Ошибка: "+item.first){mark(2)}
            button(c,"Не проверено: "+item.first){mark(0)}
            when(item.third){
                "midi"->button(c,"Открыть MIDI-диагностику"){diagnostics()}
                "notes"->button(c,"Открыть тренажёр нот"){notePracticeTab()}
                "lab"->button(c,"Открыть лабораторию"){labHome()}
                "course"->button(c,"Открыть учебные миры"){gameHome()}
                "backup"->button(c,"Открыть резервное копирование"){backupMenu()}
            }
        }
        button(body,"Назад в профиль"){profileTab()}
    }
    private fun extraTab(){''')
patch(tests/"NavigationInstrumentedTest.kt",
      '            main{tab("Профиль");button("Оформление и доступность");title("Оформление и доступность");returnHome()}',
      '''            main{tab("Профиль");button("Центр диагностики");title("Центр диагностики")
                button("Работает: Обновление приложения")
                button("Назад в профиль");button("Центр диагностики")
                title("Работает")
                button("Ошибка: Обновление приложения");title("Ошибка")
                button("Не проверено: Обновление приложения");title("Не проверено")
                button("Назад в профиль");returnHome()
            }
            main{tab("Профиль");button("Оформление и доступность");title("Оформление и доступность");returnHome()}''')
gradle=root/"app/build.gradle.kts"
patch(gradle,'versionName = "3.8.26-stable-signing"','versionName = "3.8.27-diagnostics"')
patch(gradle,"versionCode = 52","versionCode = 53")
print("3.8.27: manual QA center with version-scoped results and navigation regression test.")
