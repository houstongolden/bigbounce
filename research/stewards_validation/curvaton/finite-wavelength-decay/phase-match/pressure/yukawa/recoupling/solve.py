"""Conservative background check with an initially cold radiation bath."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import roots_legendre

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from check import D, MASS, R, VACUUM_Y, phase, temperature

REFERENCE = json.loads((HERE.parent/"results.json").read_text())
TARGET = .02*D
G_VISIBLE, G_FERMION = 106.75, 3.5
REFERENCE_T = REFERENCE["diagnostics"][0]["T_over_m_decay"]
FRACTION = G_FERMION/(G_VISIBLE+G_FERMION)
END_N = 15.


def portal_kernel(ratio, turnover):
    """Temperature kernel in units of the reference decay temperature."""
    return ratio**5 / (1 + (turnover / ratio)**4)


def evolve(y, exchange, *, turn=200, tol=3e-10, order=64, raychaudhuri=False,
           offset=0., trajectory=False, fermion_degrees=G_FERMION,
           transport_points=0, visible_degrees=G_VISIBLE, portal_turnover=0.,
           portal_current=None, handoff_over_reference=None):
    r0 = R*(fermion_degrees*.1**4)/(visible_degrees+fermion_degrees*.1**4)
    s0,v0 = np.asarray(phase["initial"]) + offset*np.asarray(phase["entropy_direction"])
    vacuum_width = y*y/(8*np.pi)
    h0 = np.sqrt(R+(s0*s0+v0*v0)/6)
    # Near equal temperatures, the fractional bath-temperature difference relaxes
    # at exchange * H_ref at T_ref, with both heat capacities included.
    reference_rad = REFERENCE["decay_radiation_density_over_3Mp2m2"]
    fraction = fermion_degrees/(visible_degrees+fermion_degrees)
    gamma_mix = exchange * D * reference_rad * fraction*(1-fraction) * .8
    nodes, weights = roots_legendre(order)
    angle = np.pi*(nodes+1)/4
    angular_weight = weights*np.sin(angle)**2

    def transfer(tv, tf):
        if portal_current is not None:
            return gamma_mix * portal_current(tv/REFERENCE_T, tf/REFERENCE_T)
        return gamma_mix*(
            portal_kernel(tv/REFERENCE_T, portal_turnover)
            - portal_kernel(tf/REFERENCE_T, portal_turnover)
        )

    def decay(tf, sigma):
        phase_space = np.maximum(0.,1-(2*y*sigma/MASS)**2)**1.5
        return vacuum_width*np.tanh(.25/tf)*phase_space

    def early(t,state):
        s,v,visible,fermion,n,comoving_h2 = state
        h = np.sqrt(comoving_h2)*np.exp(-2*n) if raychaudhuri else np.sqrt(visible+fermion+(s*s+v*v)/6)
        tv,tf = temperature(visible,visible_degrees),temperature(fermion,fermion_degrees)
        j = transfer(tv,tf)
        deposit = decay(tf,s)*v*v/3
        return [v,-3*h*v-s-decay(tf,s)*v,-4*h*visible-j,-4*h*fermion+j+deposit,
                h,h*np.exp(4*n)*(2*s*s-v*v)/3]

    def peak(t,state):
        return state[1]
    peak.direction = -1
    first = solve_ivp(early,(0,(turn+2)*2*np.pi),[s0,v0,R-r0,r0,0.,h0*h0],
                      rtol=tol,atol=tol*1e-8,dense_output=True,events=peak,method="DOP853")
    assert first.success
    center = first.t_events[0][turn-1]
    n0 = first.sol(center)[4]
    s,v,visible,fermion,n,_ = first.sol(center+np.pi*nodes)
    n_shift = n-n0
    average = lambda x: weights@x/2
    cold = average(np.exp(3*n_shift)*(s*s+v*v)/6)
    visible = average(np.exp(4*n_shift)*visible)
    fermion = average(np.exp(4*n_shift)*fermion)
    match_h = np.sqrt(cold+visible+fermion)

    def late(n,state):
        cold,visible,fermion = np.exp(state[:3])
        h = np.sqrt(state[3])*np.exp(-2*(n-n0)) if raychaudhuri else np.sqrt(cold+visible+fermion)
        tv,tf = temperature(visible,visible_degrees),temperature(fermion,fermion_degrees)
        j = transfer(tv,tf)
        # 4/pi times the integral of sin²(angle) * width over the quadrant.
        width = angular_weight@decay(tf,np.sqrt(6*cold)*np.cos(angle))
        fuel = width*cold
        return [-3-width/h,-4-j/(h*visible),-4+(j+fuel)/(h*fermion),
                np.exp(4*(n-n0))*cold]

    def crossing(target, terminal):
        def event(n,state):
            return np.sqrt(np.exp(state[:3]).sum())-target
        event.terminal = terminal
        return event

    events = [crossing(D,False),crossing(TARGET,True)]
    if handoff_over_reference is not None:
        events.append(crossing(handoff_over_reference*D,False))
    second = solve_ivp(late,(n0,END_N),[*np.log([cold,visible,fermion]),match_h*match_h],
                       rtol=tol,atol=tol*1e-10,method="Radau" if portal_current is not None else "DOP853",
                       max_step=.045,dense_output=True,
                       events=events)
    assert second.success and all(len(row)==1 for row in second.t_events)
    # With no independent H integration, the integrated H still tests conservation.
    measured = first.y[:,first.t <= center]
    s,v,vis,ferm,n,h_check = measured
    h_exact = np.sqrt(vis+ferm+(s*s+v*v)/6)
    early_error = max(abs(np.sqrt(h_check)*np.exp(-2*n)/h_exact-1))
    late_h_check = np.sqrt(second.y[3])*np.exp(-2*(second.t-n0))
    late_error = max(abs(late_h_check/np.sqrt(np.exp(second.y[:3]).sum(axis=0))-1))
    t_ferm = temperature(ferm,fermion_degrees)
    z = abs(y*s)/(MASS*t_ferm)
    late_c,late_v,late_f = np.exp(second.y[:3])
    late_tf = temperature(late_f,fermion_degrees)

    def snapshot(index):
        n = second.t_events[index][0]
        c,v,f = np.exp(second.y_events[index][0][:3])
        tv,tf = temperature(v,visible_degrees),temperature(f,fermion_degrees)
        return dict(N=float(n), fermion_to_visible_temperature=float(tf/tv),
                    curvaton_fraction=float(c/(c+v+f)), fermion_fraction=float(f/(c+v+f)),
                    peak_daughter_mass_over_temperature=float(y*np.sqrt(6*c)/(MASS*tf)))

    pre_match = dict(
        max_thermal_force_bound=float(max((y*t_ferm)**2/6)),
        max_fermion_fraction_while_daughters_heavier_than_temperature=float(
            max(np.where(z>1,ferm/(h_exact*h_exact),0))
        ),
    )
    result = dict(vacuum_width_over_m=vacuum_width,y=y,exchange=exchange,early=pre_match,
                late_max_thermal_force_bound=float(max((y*late_tf)**2/6)),
                early_raychaudhuri_relative_error=float(early_error),
                late_raychaudhuri_relative_error=float(late_error),
                reference_decay=snapshot(0),final=snapshot(1))
    if handoff_over_reference is not None:
        result["handoff"] = snapshot(2)
        loss = 1 - np.exp(second.y_events[2][0][0] + 3*(result["handoff"]["N"]-n0))/cold
        result["handoff"]["comoving_condensate_loss_since_averaging"] = float(loss)
    if trajectory:
        grid = np.linspace(0.,result["final"]["N"],241)
        early_grid = grid[grid<n0]
        time = np.interp(early_grid,first.y[4],first.t)
        s,v,v_bath,f_bath = first.sol(time)[:4]
        c_late,v_late,f_late = np.exp(second.sol(grid[grid>=n0])[:3])
        c_all = np.r_[(s*s+v*v)/6,c_late]
        v_all,f_all = np.r_[v_bath,v_late], np.r_[f_bath,f_late]
        result["trajectory"] = dict(
            N=grid.tolist(),
            temperature_ratio=(temperature(f_all,fermion_degrees)/temperature(v_all,visible_degrees)).tolist(),
            condensate_fraction=(c_all/(c_all+v_all+f_all)).tolist(),
            thermal_force_bound=((y*temperature(f_all,fermion_degrees))**2/6).tolist(),
        )
    if transport_points:
        grid = np.linspace(n0,result["final"]["N"],transport_points)
        c_all,v_all,f_all = np.exp(second.sol(grid)[:3])
        result["transport"] = dict(
            N=grid, H_over_m=np.sqrt(c_all+v_all+f_all),
            visible_temperature_over_m=temperature(v_all,visible_degrees),
            fermion_temperature_over_m=temperature(f_all,fermion_degrees),
            condensate_fraction=c_all/(c_all+v_all+f_all),
            hidden_fraction=f_all/(c_all+v_all+f_all),
            exchange_prefactor=gamma_mix,
        )
    return result


def main():
    sys.path.insert(0, str(HERE.parents[1]/"thermal-rate"))
    from measure import expansion
    reference_n = expansion(0,lambda rad:(D,0.))
    rows = []
    for exchange in (0.,.1,1.,10.):
        ratio = brentq(lambda ratio: evolve(VACUUM_Y*ratio,exchange)["final"]["N"]-reference_n,
                       .65,2.8,xtol=2e-9)
        row = evolve(VACUUM_Y*ratio,exchange)
        assert abs(row["final"]["N"]-reference_n)<1e-8
        row["passes_background_criteria"] = (
            max(row["early"]["max_thermal_force_bound"],row["late_max_thermal_force_bound"]) < .1
            and row["final"]["curvaton_fraction"] < 1e-6
            and abs(row["final"]["fermion_to_visible_temperature"]-1) < .02
        )
        rows.append(row)
    selected = next(x for x in rows if x["passes_background_criteria"])
    fixed = dict(y=selected["y"], exchange=selected["exchange"])
    ray = evolve(**fixed, raychaudhuri=True)
    fine = evolve(**fixed,tol=3e-11,turn=100,order=128)
    np.testing.assert_allclose(ray["final"]["N"],selected["final"]["N"],atol=2e-7,rtol=0)
    np.testing.assert_allclose(fine["final"]["N"],selected["final"]["N"],atol=3e-5,rtol=0)
    assert all(x["early_raychaudhuri_relative_error"] < 2e-7
               and x["late_raychaudhuri_relative_error"] < 2e-7 for x in [*rows,ray,fine])
    def zeta(options):
        step=2e-6
        values=[evolve(**fixed, **options, offset=i*step)["final"]["N"] for i in (-2,-1,1,2)]
        a,b,c,d=values
        return (a-8*b+8*c-d)/(12*step)

    base_zeta, fine_zeta = zeta({}), zeta(dict(tol=3e-11,order=128))
    np.testing.assert_allclose(fine_zeta,base_zeta,atol=3e-4,rtol=0)
    trajectories = {str(row["exchange"]): evolve(row["y"],row["exchange"],trajectory=True)["trajectory"]
                    for row in rows}
    print(json.dumps(dict(reference_N=reference_n,rows=rows,selected_exchange=selected["exchange"],
                          trajectories=trajectories,
                          separate_universe_derivative=base_zeta, refined_derivative=fine_zeta,
                          independent_raychaudhuri=ray,refined=fine),indent=2,allow_nan=False))


if __name__ == "__main__":
    main()
