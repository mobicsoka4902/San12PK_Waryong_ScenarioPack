import cv2,numpy as np,json
C='''양평 903 78;북평 802 135;계 709 143;남피 730 205;평원 769 258;업 694 282;진양 613 243;북해 846 258;하비 889 385;소패 831 380;복양 781 316;진류 683 347;허창 683 409;여남 704 457;낙양 594 344;장안 503 351;천수 414 320;서량 347 238;한중 431 402;자동 382 443;성도 361 508;강주 416 544;영안 498 519;상용 512 438;완 591 414;신야 628 479;양양 565 512;강하 661 537;여강 757 522;수춘 781 452;건업 836 490;오 910 488;회계 920 563;시상 721 582;강릉 582 577;장사 651 604;무릉 521 635;영릉 584 666;계양 666 678;운남 395 690'''
C=[(a,float(x)/2.4,float(y)/2.4) for a,x,y in (l.split() for l in C.split(';'))]
s=cv2.imread('sel.png'); s=s[10:325,95:410]; ox,oy=95,10
C=[(a,x-ox,y-oy) for a,x,y in C]
K=4; b=cv2.resize(s,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); lab=cv2.cvtColor(cv2.medianBlur(b,5),cv2.COLOR_BGR2LAB).astype(np.float32)
H,W=lab.shape[:2]
# 씨앗 색: 점 옆 땅
col=[]
for a,x,y in C:
    X,Y=int(x*K),int(y*K); r=14*K//4+6; p=[]
    for dx,dy in((-r,0),(r,0),(0,-r),(0,r)):
        p.append(lab[max(0,Y+dy-3):Y+dy+4,X+dx-3:X+dx+4].reshape(-1,3))
    col.append(np.median(np.concatenate(p),0))
col=np.array(col)
# 후보: 색이 비슷한 화소 가운데 씨앗과 이어진 것
mk=np.zeros((H,W),np.int32)
for i,(a,x,y) in enumerate(C):
    d=np.linalg.norm(lab-col[i],axis=2); m=(d<(16 if a!='운남' else 34)).astype(np.uint8)
    X,Y=int(x*K),int(y*K); cv2.rectangle(m,(X-14,Y-14),(X+14,Y+14),1,-1)
    if a in('남피','평원','업'):
        g=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY).astype(np.float32); bh=cv2.morphologyEx(cv2.GaussianBlur(g,(0,0),1.2),cv2.MORPH_BLACKHAT,np.ones((17,17),np.uint8)); m[(bh>7)]=0; cv2.rectangle(m,(X-14,Y-14),(X+14,Y+14),1,-1)
        m=cv2.erode(m,np.ones((3,3),np.uint8)); cv2.imwrite('m_'+a+'.png',m*255)
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); n,L=cv2.connectedComponents(m); q=(L==L[Y,X]).astype(np.uint8)
    q=cv2.erode(q,np.ones((5,5),np.uint8)); n,L=cv2.connectedComponents(q); q=L==L[Y,X]; mk[q]=i+2; print(a,int(q.sum()/K/K),end=' ')
hsv=cv2.cvtColor(b,cv2.COLOR_BGR2HSV); land=mk>1
far=cv2.dilate(land.astype(np.uint8),np.ones((25,25),np.uint8))==0; mk[far]=1
w=cv2.watershed(cv2.medianBlur(b,3),mk.copy()); w[w<1]=0
np.save('reg.npy',w); json.dump([[a,x,y] for a,x,y in C],open('dots.json','w'),ensure_ascii=False)
rng=np.random.RandomState(3); pal=rng.randint(60,255,(45,3)).astype(np.uint8); pal[0]=0; pal[1]=30
o=pal[w]; cv2.imwrite('reg.png',np.hstack([b,o]))
