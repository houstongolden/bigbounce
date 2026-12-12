"""Enclose endpoint signs for the common G zeros using the calibrated seed box."""
from angle_certificate import B, ENTRY, EXIT, march, seed, bounce


def G(state):
    y = state[1]
    return 1-10000000*(y*y/2)**3


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Use assertions")
    for direction,end in ((-1,ENTRY),(1,EXIT)):
        endpoint = march(end,direction)
        value = G(endpoint)
        assert value>B('0.99')
        print("G boundary",direction,value.str(14),flush=True)
    H,y,s = bounce(seed)
    assert G((H,y,s)) < -1
    assert H+s/2-B('.0015')*y**3 < 0
    print("G at bounce",G((H,y,s)).str(14))
    print("PASS: both boundary G > 0.99, bounce G < -1 and D < 0 in all directions")
