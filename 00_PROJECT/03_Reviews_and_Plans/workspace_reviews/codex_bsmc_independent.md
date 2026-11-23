# Codex independent derivation before other reviews

Sources: current control.tex and v6 equations 8-22 (v6 differs from source).

Let h=e_theta, x=e_x, y=e_y, q=sat(wrap(h+c*y)/phi2).
V0=(x*x+y*y)/2+(1-cos(h))/k2.
Under exact velocity realization, all omega*x*y terms cancel. Derivative is exactly
V0dot=-k1*x*x-(vd*k3/k2)*sin(h)^2-Ks1*x*sat(x/phi1)-(Ks2/k2)*sin(h)*q.
Last term is indefinite because sign(h) and sign(h+c*y) may differ even arbitrarily near zero. This is a certificate gap, not proof of instability. With x=0, h=epsilon, y=-10*epsilon, c=2 and circular gains, the leading coefficient of V0dot/epsilon^2 is [Ks2*19/phi2-vd*k3]/k2 > 0 (vd=.108, k3=4.6899, Ks2=.01841, phi2=.21354, k2=12.8544). This supplies an arbitrarily local counterexample to V0dot<=0 for that candidate.

For constant vd=vr>0 and wd=wr, inactive limits, exact states, inside both saturation boundaries and the angle branch, A=[[-alpha,wr,0],[-wr,0,vr],[0,-beta,-gamma]]; alpha=k1+Ks1/phi1; beta=vr*k2+Ks2*c/phi2; gamma=vr*k3+Ks2/phi2. Characteristic polynomial coefficients: a1=alpha+gamma, a2=alpha*gamma+vr*beta+wr^2, a3=alpha*vr*beta+gamma*wr^2. a1*a2-a3=alpha*gamma*(alpha+gamma)+gamma*vr*beta+alpha*wr^2>0. Thus A Hurwitz for positive nominal gains/c/phi, nonnegative compensation gains. P=integral_0^infinity exp(A^T*t)exp(A*t)dt is positive definite and solves A^T P+PA=-I. For r(e)=O(norm(e)^2), derivative of e^T P e <= -norm(e)^2+2 norm(P)K norm(e)^3, hence <=-.5 norm(e)^2 for norm(e)<=1/(4 norm(P)K). Choose an invariant sublevel ellipsoid inside that radius and all smoothness/limit boundaries. Then VL(t)<=VL(0)exp[-t/(2lambda_max(P))], and norm(e(t))<=sqrt(cond(P))*exp[-t/(4lambda_max(P))]*norm(e(0)). This is full local exponential proof, not global/sample-data robustness.

There is no required Ks2 lower bound merely for this local nominal stability proof; Ks2=0 still works. A sliding reaching claim is different: sigma_dot=wd+c*vd*sin(h)-(1+c*x)*omega, so an additive Ks2 term in BSMC does not implement the standalone reaching law unless equivalent dynamics are accounted for. A universal Ks2>disturbance rule cannot be asserted without channel and bound assumptions.

Potential alternative design, not the recorded algorithm: replace angular correction by Ks2*sat(sin(h)/phi2), giving a nonpositive extra V0 term. Only state local convergence under proper autonomous assumptions and invariant-set analysis; this loses direct lateral compensation and needs new validation. Do not silently substitute it into the paper.

Residual bound missing a negative y term does not alone establish full-vector ultimate boundedness. Arbitrary time-varying references cannot be covered by a constant-reference Hurwitz proof; frozen-time stability alone is insufficient. Deployed code unavailable means implementation claims must remain conditional.
