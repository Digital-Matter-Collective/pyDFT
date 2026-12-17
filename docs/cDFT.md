# Configuration files

Configuration files are json files with run parameters.

All parameters are briefly described in the table. Nested parameters are
provided as `fluid: name`. Unknown parameters are rejected at every nesting
level to catch configuration typos.

If the Picard method reaches `max_picard_iter` without satisfying its
convergence criteria, the calculation stops with `ConvergenceError` and does
not save an incomplete result.


## fluid: Block of parameters describing fluid
| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| fluid: name | Fluid fluid | - |
| fluid: density | Block of parameters describing fluid density | - |
| fluid: density: unit | density units| 3 possible values: "dimensionless", "kgm3", "gsm3".  |
| fluid: density: value | density value in dimensionless units, $kg/m^3$ or $g/sm^3$ respectively| Dimensionless density: between 0 and 1. In other units >0. |
| fluid: epsilon_ff | Lennard-Jones potential well depth | >0 |
| fluid: sigma_ff | distance at which the particle-particle potential energy is zero in Lennard-Jones potential, m | >0 |
| fluid: T | System temperature, K | >0 |
| fluid: mol_mass | Block of parameters describing molecular mass| - |
| fluid: mol_mass: unit | Molecular mass units. Molar mass in $g/mol$ is also allowed for convenience. | 4 possible values: "dalton", "kg", "g", "gmol". |
| fluid: mol_mass: value | Molecular mass value in $daltons$, $kg$ per molecule, $g$ per molecule or $g/mol$, respectively. | >0 |

## solid: Block of parameters describing solid wall of the pore
| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| solid: name | Solid name | - |
| solid: epsilon_ss | Lennard-Jones potential well depth | >0 |
| solid: sigma_ss | Distance at which the particle-particle potential energy is zero in Lennard-Jones potential, m | >0 |
| solid: rho_s | Solid density, $1/m^3$ | >0 |
| solid: delta_s | Distance between wall atom layers, m | >0 |

## calc_misc: Miscellaneous calculation parameters
| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| calc_misc: H_cc | Distance between opposite pore wall atom centers, m | >0, >sigma_ss |
| calc_misc: num | Discrete grid number of points, $2 * num - 1$ points in resulting grid. Optional. | Integer >=2, estimated during calculation as 50 points per fluid molecule diameter if not provided |
| calc_misc: max_picard_iter | Sets max number of picard iterations. Optional. | Positive integer, 500000 if not provided |
| calc_misc: max_alpha_iter | Sets max number of picard iterations for alpha search. Optional. | Positive integer, 1000 if not provided |
| calc_misc: max_alpha_iter | Distance from the center of the carbon atom on the wall to the 0 potential. Optional. | Possible values: "fixed", Any. $0.9 * sigma_sf$ if "fixed". Calculated if not provided or any other value provided |

## results: Parameters determining what to do with calculation results
| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| results: save_data | Toggle to save calculation results. Optional. | True/False. True if not provided. | 
| results: save_images | Toggle to save graphs. Optional. | True/False. True if not provided. | 
| results: show_images | Toggle to show graphs in popup window. Optional. | True/False. False if not provided. | 
| results: save_report | Toggle to save report containing input data of calculation. Optional. | True/False. True if not provided. | 
| results: path_to_save | Non-empty relative path (from cwd) used to save results. An existing directory is reused. If the path is occupied by a file, underscores are appended until an available directory path is found. | Non-empty string. |

## [Configuration file example](../data/input_test.json):

```json
{
    "fluid": {
        "name": "Nitrogen",
        "density":{
            "unit": "dimensionless",
            "value": 0.44732
        },
        "epsilon_ff": 94.45,
        "sigma_ff": 3.575e-10,
        "T": 77.4,
        "mol_mass": {
            "unit": "dalton",
            "value": 28
        }
    },
    "solid": {
        "name": "Carbon",
        "sigma_ss": 3.4e-10,
        "epsilon_ss": 28,
        "rho_s": 1.14e+29,
        "delta_s": 3.35e-10
    },
    "calc_misc": {
        "H_cc": 3.6e-09,
        "num": 931,
        "max_picard_iter": 500000,
        "max_alpha_iter": 1000,
        "z0": "fixed"
    },
    "results": {
        "save_data": true,
        "save_images": true,
        "show_images": true,
        "save_report": true,
        "path_to_save": "result"
    }
}
```
