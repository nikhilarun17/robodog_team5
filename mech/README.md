## Google drive link
https://drive.google.com/drive/folders/173-rKA7lbqHj9ADYaVfGvC7ZhD0wgU1m

Image: ![
](image.png)
## Mech side
Designed a complete quadruped robot chassis in Fusion 360 with a rectangular body (290×150×65mm) mounted on four 3-DOF legs. Each leg consists of a femur link (120mm) and tibia link (160mm), both designed as flat plates sized from bending stress calculations, connected via revolute joints at the hip and knee. The full assembly was mirrored to all four corners of the body, giving the robot a standing quadruped pose with correct leg geometry and joint structure.


## Difficulties faced
Getting the sketch profiles to close properly as one continuous loop was the main modeling difficulty, the inner wall kept forming a separate closed rectangle instead of merging with the outer boss profile
Flat plate approach was chosen over round tubes because servo bodies need a flat mounting face, this required recalculating cross-section thickness (12mm) to compensate for the lower stiffness of flat plates compared to hollow tubes
Mirroring the leg assembly to all four corners required careful joint and component naming so Fusion didn't confuse which joint belonged to which leg instance
Imported component STEP files (servos, Pi) came as dozens of separate sub-bodies and had to be consolidated using Rigid Group before they could be positioned inside the assembly

### - Anandhu