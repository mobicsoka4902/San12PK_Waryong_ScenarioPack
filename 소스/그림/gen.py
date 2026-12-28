# 세력도·대표 그림: 지역 모양 = 게임 시나리오 선택 화면, 세력·군주·병력 = Scenario26/27.dat (26.json, 27.json)
import cv2,numpy as np,json,base64,glob,subprocess,os
w=np.load('reg.npy'); dots=json.load(open('dots.json')); K=4
from scipy import ndimage as nd
# 땅: 라벨 2.. ; 안쪽 구멍은 가까운 지역으로
land=nd.binary_fill_holes(nd.binary_closing(w>1,iterations=6)); land=nd.binary_opening(land,iterations=2)
idx=nd.distance_transform_edt(~(w>1),return_distances=False,return_indices=True); L=np.where(land,w[tuple(idx)],0)
def keep(A,l0=2):   # 지역마다 가장 큰 한 덩이만 남기고 조각은 이웃에 붙인다
    ok=np.zeros(A.shape,bool)
    for l in range(l0,42):
        n,q,st,_=cv2.connectedComponentsWithStats((A==l).astype(np.uint8),connectivity=4); ok|=q==1+np.argmax(st[1:,4])
    ix=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); return np.where(A>0,A[tuple(ix)],0)
L=np.where(land,keep(np.where(cv2.morphologyEx(land.astype(np.uint8),cv2.MORPH_ERODE,np.ones((1,1)))>0,L,0)),0)
# 폭이 좁은 띠(관문 눈금)는 떼어 내고 이웃에 붙인다
M=np.zeros_like(L)
for l in range(2,42):
    m=cv2.morphologyEx((L==l).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))); M[m>0]=l
ix=nd.distance_transform_edt(M==0,return_distances=False,return_indices=True); L=np.where(land,keep(np.where(land,M[tuple(ix)],0)),0)
Z=2; best=None; H,W=L.shape
ls=list(range(2,42)); acc=np.zeros((H*Z,W*Z),np.float32)-1; out=np.zeros((H*Z,W*Z),np.int32)
up=lambda m,g:cv2.resize(cv2.GaussianBlur(m.astype(np.float32),(0,0),g),(W*Z,H*Z),interpolation=cv2.INTER_CUBIC)
for l in ls:   # 안쪽 경계는 넉넉히 다듬어 관문 눈금 자국을 지우고, 해안선은 덜 다듬는다
    g=up(L==l,9); m=g>acc; acc[m]=g[m]; out[m]=l
out[up(L>0,2.6)<.5]=0; out=keep(out)
def path(m):
    cs,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); s=''
    for c in cs:
        if cv2.contourArea(c)<250: continue
        p=c[:,0,:].astype(np.float32)
        q=np.stack([nd.gaussian_filter1d(p[:,i],3,mode='wrap') for i in(0,1)],1)[::4]
        s+='M'+'L'.join(f'{x/(K*Z):.2f} {y/(K*Z):.2f}' for x,y in q)+'Z'
    return s
P={d[0]:path(out==i+2) for i,d in enumerate(dots)}; P['땅']=path(out>0)
D={d[0]:(d[1],d[2]) for d in dots}; D['운남']=(118.,276.)
D2={};
for i,d in enumerate(dots):
    ys,xs=np.nonzero(out==i+2); D2[d[0]]=(xs.mean()/(K*Z),ys.mean()/(K*Z),len(xs)/(K*Z)**2)
json.dump({'P':P,'D':D,'C':D2},open('geo.json','w'),ensure_ascii=False)
print({k:tuple(round(z) for z in v) for k,v in D2.items()})
