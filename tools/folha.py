import sys,glob;from PIL import Image
n,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);f=sorted(glob.glob(f'tools/shots/{n}-*.jpg'));a=[Image.open(x) for x in f];h=int(w*a[0].height/a[0].width);r=-(-len(a)//cols);W=Image.new('RGB',(cols*w,r*h))
for i,x in enumerate(a):W.paste(x.resize((w,h)),(i%cols*w,i//cols*h))
W.save(f'tools/shots/_{n}.jpg',quality=86)
