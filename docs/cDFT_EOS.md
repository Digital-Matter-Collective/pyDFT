# Configuration files

Unknown parameters are rejected at every nesting level to catch configuration
typos.

This page describes the configuration file of the bulk c-DFT equation of
state (EOS) calculation, run by [`runner_cDFT_EOS.py`](../runner_cDFT_EOS.py)
with [`data/input_test_cDFT_EOS.json`](../data/input_test_cDFT_EOS.json) by
default.

Note that the bulk EOS calculation and the Lennard-Jones parameters search
are different procedures: the EOS is evaluated from Lennard-Jones parameters
already fitted to a concrete fluid, while the
[Lennard-Jones parameters search](config_params_description_LJ_params_search.md)
fits those parameters to experimental isotherm data.

## fluid: Block of parameters describing fluid
| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| fluid: name | The name of the considered fluid | - |
| fluid: T | The system temperature, K | >0 |
| fluid: T_c | The critical temperature of the fluid, K | >0 |
| fluid: epsilon_ff | The well depth of Lennard-Jones potential between fluid molecules, K. Usually obtained from the Lennard-Jones parameters search. | >0 |
| fluid: sigma_ff | The distance at which the Lennard-Jones potential between fluid molecules is zero, m. Usually obtained from the Lennard-Jones parameters search. | >0 |
| fluid: mol_mass | Block of parameters describing molecular mass | - |
| fluid: mol_mass: unit | Molecular mass units. Molar mass in $g/mol$ is also allowed for convenience. | 4 possible values: "dalton", "kg", "g", "gmol". |
| fluid: mol_mass: value | Molecular mass value in $daltons$, $kg$ per molecule, $g$ per molecule or $g/mol$, respectively. | >0 |
| fluid: isotherm_file | The relative path (from cwd) to the experimental isotherm data file used to compare the EOS against. Prepared as described in the Lennard-Jones parameters search documentation. | Non-empty string. |


## calc_misc: The parameters of calculation
| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| calc_misc: r_cut | The cut-off distance of Lennard-Jones potential in sigma_ff units | `"inf"` or a positive number (`float`) |
| calc_misc: P_phtr | The pressure of phase transition, MPa. Optional. Inside the phase transition density range the EOS is flattened to this pressure. | >0 (`float`). If not provided, no phase transition flattening is applied. |
| calc_misc: rho_min | The minimal density of the phase transition range, kg/m^3. Optional. | >0 (`float`). If not provided, it is calculated by the inverse EOS function from the vapour branch of the isotherm data. |
| calc_misc: rho_max | The maximal density of the phase transition range, kg/m^3. Optional. | >0 (`float`). If not provided, it is calculated by the inverse EOS function from the liquid branch of the isotherm data. |


## results: Parameters determining what to do with calculation results
| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| results: save_data | Toggle to save calculation results. Optional. | True/False. True if not provided. |
| results: save_images | Toggle to save graphs. Optional. | True/False. True if not provided. |
| results: show_images | Toggle to show graphs in popup window. Optional. | True/False. False if not provided. |
| results: save_report | Toggle to save report containing input data of calculation. Optional. | True/False. True if not provided. |
| results: path_to_save | Non-empty relative path (from cwd) used to save results. An existing directory is reused. If the path is occupied by a file, underscores are appended until an available directory path is found. | Non-empty string. |

## [Configuration file example](../data/input_test_cDFT_EOS.json):

```json
{
    "fluid": {
        "name": "carbon dioxide",
        "T": 273.0,
        "T_c": 304.0,
        "epsilon_ff": 231.04,
        "sigma_ff": 3.610,
        "mol_mass": {
            "unit": "dalton",
            "value": 44
        },
        "isotherm_file": "./data/carbon_dioxide273.csv"
    },
    "calc_misc": {
        "r_cut": "inf",
        "P_phtr": 3.47,
        "rho_min": 90.75,
        "rho_max": 928.43
    },
    "results": {
        "save_data": true,
        "save_images": true,
        "show_images": false,
        "save_report": true,
        "path_to_save": "result"
    }
}
```