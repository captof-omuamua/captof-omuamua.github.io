import sys, pathlib
from PIL import Image
P=pathlib.Path(sys.argv[1]); out=pathlib.Path('E:/pf/portfolio-site/assets/img')
srcs=list((P/'portfolio-images').glob('*'))+list((P/'projects/scrape-kit/docs').glob('*.png'))
sd=P/'projects/sheet-doctor/docs/img'
srcs+=[sd/n for n in ['dashboard.png','app_result.png','excel_issues.png','excel_cleaned_orders.png','excel_chart_monthly_trend_1.png']]
for s in srcs:
    im=Image.open(s); 
    if im.mode not in('RGB','RGBA'): im=im.convert('RGB')
    if s.name=='profile-photo.jpg': im.thumbnail((640,640))
    elif im.width>1600: im=im.resize((1600,round(im.height*1600/im.width)),Image.LANCZOS)
    d=out/(s.stem.replace('_','-')+'.webp'); im.save(d,'WEBP',quality=80,method=6)
    print(d.name,im.size,d.stat().st_size//1024,'KB')
