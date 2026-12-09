from pathlib import Path
from urllib.request import urlopen,Request
from urllib.parse import urlparse
out=Path("course-audit/repertoire-input")
out.mkdir(parents=True,exist_ok=True)
urls={
"crazy-jane":"https://raw.githubusercontent.com/OpenScore/Lieder/refs/heads/main/scores/Abrams%2C_Harriett/_/Crazy_Jane/lc6583907.mxl?raw=true",
"family-quarrel":"https://raw.githubusercontent.com/OpenScore/Lieder/refs/heads/main/scores/Arne%2C_Thomas/_/The_Family_Quarrel/lc28971056.mxl?raw=true",
"ah-love-but-a-day":"https://raw.githubusercontent.com/OpenScore/Lieder/refs/heads/main/scores/Beach%2C_Amy/3_Browning_Songs%2C_Op.44/2_Ah%2C_Love%2C_but_a_Day%21/lc6212193.mxl?raw=true"}
for name,url in urls.items():
    try:
        with urlopen(Request(url,headers={"User-Agent":"KeyQuest-source-audit"}),timeout=30) as f:
            data=f.read(8*1024*1024+1)
        if len(data)>8*1024*1024 or not data.startswith(b"PK"):raise ValueError("Invalid MXL")
        (out/(name+".mxl")).write_bytes(data)
        print("Downloaded exact regression source:",name,len(data))
    except Exception as e:
        print("::warning::Regression source unavailable: "+name+" "+str(e))
