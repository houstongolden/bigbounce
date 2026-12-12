"""Plot the proved regions and the finite-width threshold bracket."""
from pathlib import Path
import matplotlib.pyplot as plt


assert "PASS: rectangle vertices" in Path("coefficient-region.txt").read_text()
ink,green,red = "#142E42","#00655C","#A53A1E"
fig,(ax,bx) = plt.subplots(1,2,figsize=(10,4.6),layout='constrained')
ax.fill([-300,300,300,295.2,-300],[2.5,2.5,1.5,.6224,1.5],color="#C0E8E1")
ax.fill([-300,300,300,-300],[2.5,2.5,1.5,1.5],color="#85D0C2")
ax.plot([0,300],[2,.6],ls='--',color=ink,lw=1)
ax.scatter([0],[2],color=ink,s=33)
ax.text(-20,2,"Cubic",ha="right",va="center",color=ink)
ax.text(0,2.31,"0.13 < c² < 16",ha="center",color=ink,weight='bold')
ax.text(-15,1.36,"0.00001 < c² < 16",ha='center',color=green,fontsize=9)
ax.scatter(300,.6,color=red,s=40)
ax.text(273,.57,"Mixed",ha="right",va="top",color=red)
ax.set(xlim=(-335,340),ylim=(.37,2.62),xlabel="Quadratic coefficient a",ylabel="Cubic coefficient b  (millions)")
ax.set_xticks([-300,-150,0,150,300])
ax.set_title("Certified region",loc="left",fontweight='bold',color=ink)
bx.axvspan(1.57,1.59,color="#F9DDD2")
bx.axvspan(1.60,1.62,color="#C0E8E1")
bx.set_xlim(1.57,1.62)
bx.set_ylim(0,1)
bx.set_yticks([])
bx.set_xticks([1.57,1.59,1.60,1.62])
bx.set_xlabel("Distance from mixed toward cubic  (%)")
bx.text(1.580,.58,"Negative",ha="center",color=red,weight='bold')
bx.text(1.580,.47,"One direction\nat one field value",ha="center",va="top",color=red,fontsize=9)
bx.text(1.61,.58,"Positive",ha="center",color=green,weight='bold')
bx.text(1.61,.47,"All directions\nacross the interval",ha="center",va="top",color=green,fontsize=9)
bx.text(1.595,.5,"Unresolved",rotation=90,ha="center",va="center",color=ink)
bx.set_title("Transition along the dashed path",loc="left",fontweight='bold',color=ink)
for pane in (ax,bx):
    pane.spines[['top','right']].set_visible(False)
bx.spines['left'].set_visible(False)
fig.savefig("coefficient-region.png",dpi=165)
