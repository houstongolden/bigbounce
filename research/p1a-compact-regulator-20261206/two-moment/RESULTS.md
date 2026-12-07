# Two matching conditions still leave a scalar mass difference

The Paper 1A vacuum comparison [with a common massless kernel](../matched/RESULTS.md) fixes the attractive threshold at $g=1$. A positive blend of the proper-time and Pauli–Villars kernels can also match the sharp kernel's finite term of order $y$ near the threshold, where $y=M^2/\Lambda_0^2$. The blend still gives a strictly smaller positive mass for **every** $g>1$. This is a counterexample to determining the full scalar mass curve from those two matching conditions.

![Sign changes of the regulator difference and the residual kernel difference after matching](twice-matched-kernels.png)

## The matching conditions

Let $H,T,V$ be the Laplace transforms of the sharp, proper-time, and two-subtraction Pauli–Villars densities $h,t,v$ in the previous comparison. Set $a=1/(2\log 2)$, $L=\log(2/a)$, and let $\gamma$ denote Euler's constant. All three transforms take value 1 at zero. Their deficits have the expansion

$$
1-K(y)=y\log(1/y)+c_K y+d_K y^2+O(y^3).
$$

| Kernel | $c_K$ | $d_K$ |
| --- | ---: | ---: |
| Sharp | $0$ | $1$ |
| Proper time | $1-\gamma$ | $1/2$ |
| Pauli–Villars | $1-L$ | $3/(4a)$ |

For example, $T=e^{-y}-yE_1(y)$ and $V=f(y)-2f(y+a)+f(y+2a)$ with $f(z)=z\log z$. The mixture $B=qT+(1-q)V$ matches the sharp finite term when $q=(L-1)/(L-\gamma)=0.04469717639094$. With $\Delta=qt+(1-q)v-h$, massless matching gives $\int\Delta=0$. All three densities share a $1/s^2$ tail, so $s\Delta$ is absolutely integrable. Differentiating the difference of the transforms at zero then gives $\int s\Delta=0$ from the matched finite term.

## Strict inequality at every positive mass

Write $b=1-a$, $c=2a-1$ and multiply $\Delta(s)$ by $s^2 e^{as}$. The resulting function is

$$
F_+(s)=(1+s)e^{-bs}+(1-q)e^{-as}-2(1-q)\quad(s\ge1)
$$

and $F_-(s)=F_+(s)-q e^{as}$ for $0<s<1$. Define $D_\pm=e^{bs}F'_\pm$. Direct differentiation gives

$$
D_+(s)=a-bs-a(1-q)e^{-cs},\qquad D_-(s)=D_+(s)-qa e^s.
$$

On the first interval, $F_-(0)=D_-(0)=0$, $D'_-(0)=2(1-q)a^2-1<0$, and $D_-''<0$. This gives a strictly negative difference below 1. On the second interval, $F_+(1)>0$, $D_+$ is strictly concave and decreases to minus infinity eventually. Since $D_+(0)=aq>0$, it has exactly one positive zero. Thus $F_+$ increases then decreases on the positive half-axis and tends to $-2(1-q)$. It has exactly one zero above 1 at $S\simeq2.40528423845$. The two strict inequalities in this argument follow, for example, from $0.72134<a<0.72135$ and $0.0446<q<0.0448$, using $0.693147<\log 2<0.693148$ and $0.577215<\gamma<0.577216$. At the jump, $F_+(1)e^{-a}>0.03$.

For each $y>0$, subtract from $e^{-ys}$ its secant through $s=1,S$. The two matched moments make the affine subtraction integrate to zero against $\Delta$. The strict convexity of the exponential gives a positive residual outside the crossing interval and a negative residual inside. The signs of $\Delta$ are negative, positive, negative. Their product is therefore strictly negative almost everywhere, so $B(y)<H(y)$. Both kernels decrease strictly from 1 to zero. Consequently their nonzero solutions of $gK(y)=1$ satisfy $M_B<M_H$ whenever $g>1$.

## Magnitude and scope

The leading difference is $H-B=0.01559677634\,y^2+O(y^3)$. At the artificial positive control $g\simeq27/(4\pi)$, the dimensionless masses are **0.681471043** for the blend and **0.683420459** for the sharp scheme, a difference of about **0.285%** relative to the sharp mass. An independent composite Simpson calculation on the signed density reproduced the five tested kernel differences within $7.2\times10^{-16}$ in this calculation. This agreement is a numerical check. The strict inequality follows from the signed-moment argument.

The blend is a formal prescription for the homogeneous vacuum scalar kernel. It matches two specified low-mass coefficients and introduces no matched physical observable. Both kernels stay positive, so the repulsive coupling still gives no nonzero real scalar root in this ansatz. The analysis leaves the coupling-sign derivation, inhomogeneous phases, and renormalized dynamics open. Prior literature compares actual parameter fitting across NJL regulators. [Kohyama, Kimura and Inagaki](https://arxiv.org/abs/1601.02411)

Reproduce the controls with `python3 check.py` and compare the output with `result.json`. The plot uses `python3 plot.py` with Matplotlib. Codex/Astra independently derived the weight, two-crossing sign structure, strict ordering and small-mass coefficient. The calculation ran on the Pro CPU with no held-out mock data or paid compute.
