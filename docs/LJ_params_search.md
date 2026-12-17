# Configuration files

Unknown parameters are rejected at every nesting level to catch configuration
typos.

## fluid: Block of parameters describing fluid
| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| fluid: name | Fluid fluid | - |
| fluid: T_c | System critical temperature, K | >0 |
| fluid: mol_mass | Block of parameters describing molecular mass| - |
| fluid: mol_mass: unit | Molecular mass units. Molar mass in $g/mol$ is also allowed for convenience. | 4 possible values: "dalton", "kg", "g", "gmol". |
| fluid: mol_mass: value | Molecular mass value in $daltons$, $kg$ per molecule, $g$ per molecule or $g/mol$, respectively. | >0 |
| fluid: isotherm_file | Relative path (from cwd) to the isotherm data file. | Non-empty string. |


## NM_params: Block of parameters describing Nelder–Mead method parameters
| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| NM_params: alpha | Reflection parameter | >0 |
| NM_params: gamma | Expansion parameter | >1 |
| NM_params: rho | Contraction parameter | >0, <1 |
| NM_params: sigma | Shrink parameter | >0, <1 |
| NM_params: calls_Max | Max number of function calls. Optional. | Positive integer, 1000 if not provided |

The search considers simplex points converged when their relative coordinate
difference is at most `sqrt(eps(float64))`, approximately `1.49e-8`. This
accounts for accumulated floating-point round-off without requiring
machine-precision equality.

## calc_misc: Miscellaneous calculation parameters
| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| calc_misc: e_min | minimal value for search area of energy Lennard-Lones fluid parameter | >0 |
| calc_misc: e_max | maximal value for search area of energy Lennard-Lones fluid parameter | >0 |
| calc_misc: s_min | minimal value for search area of scale Lennard-Lones fluid parameter, A | >0 |
| calc_misc: s_max | maximal value for search area of scale Lennard-Lones fluid parameter, A | >0, 1000 if not provided |
| calc_misc: r_cut | cut-off distance of Lennard-Jones potential | `"inf"` or a positive number |


## results: Parameters determining what to do with calculation results
| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| results: save_data | Toggle to save calculation results. Optional. | True/False. True if not provided. | 
| results: save_images | Toggle to save graphs. Optional. | True/False. True if not provided. | 
| results: show_images | Toggle to show graphs in popup window. Optional. | True/False. False if not provided. | 
| results: save_report | Toggle to save report containing input data of calculation. Optional. | True/False. True if not provided. | 
| results: path_to_save | Non-empty relative path (from cwd) used to save results. An existing directory is reused. If the path is occupied by a file, underscores are appended until an available directory path is found. | Non-empty string. |

## [Configuration file example](../data/input_LJ.json):

```json
{
    "fluid": {
        "name": "carbon dioxide",
        "T_c": 305,
        "mol_mass": {
            "unit": "dalton",
            "value": 44
        },
        "isotherm_file": "./data/isotherm_fluid_data.csv"
    },
    "NM_params": {
        "alpha": 1,
        "gamma": 2,
        "rho": 0.5,
        "sigma": 0.5,
        "calls_Max": 10000
    },
    "calc_misc": {
        "e_min": 200,
        "e_max": 300,
        "s_min": 3,
        "s_max": 4,
        "r_cut": "inf"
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
