# My original vehicle-optimisation project

I completed *Vehicle Energy Optimisation over Undulating Terrain* as my final-year physics project. I wanted to minimise the mechanical energy used by a Ford Fiesta over a fixed hilly route, subject to a journey-time constraint. Without that constraint, reducing speed would give a trivial way to lower the energy use.

The route was 1 mile (1,609.344 m), with a target time of 120 s. My later account used a tolerance of +/-0.1 s and a simulation step of 0.1 s. An earlier account gave a +/-0.5 s window, so the reconstruction keeps the tolerance configurable. The car started from rest; my account did not specify that it had to stop at the finish.

I divided the route into 1, 2, 4, 8 and 16 distance-based throttle sections. Sixteen was the highest resolution I attempted because further sections made the optimisation slow. An outer Nelder-Mead search varied the throttle profile. For each proposed profile, an inner Nelder-Mead search adjusted a single scale to meet the time target. I compared the resulting shaft work with a separately time-matched constant-throttle run on the same route. Energy was the sum of engine torque times angular speed times elapsed step duration.

Gear selection ran inside the forward simulation. It predicted the effect of holding the current gear or shifting, using the speed, engine rpm, gradient and available wheel force. An upshift had to support the current speed and reduce predicted energy. I used a margin before shifting up to reduce repeated shifts between gears on a climb. The optimised drives built speed before a hill and allowed speed to fall near the crest.

My original write-up reported savings of up to 34% against constant throttle. That is a historical result from the university project, not a target for choosing the reconstruction's inputs. The reconstruction must report the savings it obtains on its own stated inputs. A free finishing speed also affects how much kinetic energy each strategy carries over the line.

I did not supply the original code or report for the first reconstruction. The exact terrain, vehicle variant, torque-curve shape, throttle boundaries and forecast settings therefore use labelled substitute inputs where the original details were unavailable. I supplied more detailed optimiser settings on 28 November 2026 from my original code and notes. The reconstruction's evidence ledger separates the supplied account, published Ford values and modelling assumptions.
