# Configuration files

Two distinct types of parallel calculations are supported:
- running multiple calculations from the directory containing multiple configuration files
- running multiple calculations based on same configuration file with parameters variation

Unknown parameters are rejected at every nesting level to catch configuration
typos.

## Multiple calculations from the directory

All configuration files in directory must adhere to the same configuration file style: [config file description](cDFT.md).
Only regular files with the `.json` extension are read, in filename order.

In addition to this separate config file, containing parallel calculation parameters must be created. All parameters are briefly described in table. Nested parameters are provided as 'fluid: name'. 


### results: Parameters determining what to do with calculation results

Optional block. If provided, overrides "results" parameters in original configuration files.

| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| results: save_data | Toggle to save calculation results. Optional. | True/False. True if not provided. | 
| results: save_images | Toggle to save graphs. Optional. | True/False. True if not provided. | 
| results: show_images | Toggle to show graphs in popup window. Optional. | True/False. False if not provided. In multiprocessing runs always defaults to False if flag to override it not provided to run function explicitly. | 
| results: save_report | Toggle to save report containing input data of calculation. Optional. | True/False. True if not provided. | 
| results: path_to_save | Non-empty relative path (from cwd) used to save results. An existing directory is reused. If the path is occupied by a file, underscores are appended until an available directory path is found. Each run uses a subdirectory formatted as "results_dir/multirun_dir_results/config_name". | Non-empty string. |

### multiprocessing: Parameters determining multiprocessing calculation.

| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| multiprocessing: process_number | Number of parallel processes to run. | Non-negative integer. 0 selects the process count automatically; the count is at least 1 and does not exceed the number of calculations. |
| multiprocessing: configs_directory | Relative path (from cwd) to directory with JSON configuration files. | - |

### [Configuration file example](../data/input_test_multirun_dir.json):

```json
{
    "results": {
        "save_data": true,
        "save_images": true,
        "show_images": false,
        "save_report": true,
        "path_to_save": "result"
    },
    "multiprocessing": {
        "process_number": 0,
        "configs_directory": "data/parallel_dir_test"
            
    }
}
```

## Multiple calculations with parameters variation

Tree known usescases to use grid calculations:
- varying pore width H_cc
- varying density of the fluid
- varying number of point on the grid

For all other cases it's recommended to generate multiple config files and run multiple calculations from the directory. 

All parameters are briefly described in table. Nested parameters are provided as 'fluid: name'. 

## fluid: Block of parameters describing fluid

Same as [single run config file description](cDFT.md). 

## solid: Block of parameters describing solid wall of the pore

Same as [single run config file description](cDFT.md). 

## calc_misc: Miscellaneous calculation parameters

Same as [single run config file description](cDFT.md). 

### results: Parameters determining what to do with calculation results

| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| results: save_data | Toggle to save calculation results. Optional. | True/False. True if not provided. | 
| results: save_images | Toggle to save graphs. Optional. | True/False. True if not provided. | 
| results: show_images | Toggle to show graphs in popup window. Optional. | True/False. False if not provided. In multiprocessing runs always defaults to False if flag to override it not provided to run function explicitly. | 
| results: save_report | Toggle to save report containing input data of calculation. Optional. | True/False. True if not provided. | 
| results: path_to_save | Non-empty relative path (from cwd) used to save results. An existing directory is reused. If the path is occupied by a file, underscores are appended until an available directory path is found. Parameter runs use subdirectories formatted as "results_dir/multirun_results/fluid_parameter_1/fluid_parameter_2". | Non-empty string. |

### multiprocessing: Parameters determining multiprocessing calculation.

| Parameter | Description |  Limitations |
| ----------- | ----------- |  ----------- |
| multiprocessing: process_number | Number of parallel processes to run. | Non-negative integer. 0 selects the process count automatically; the count is at least 1 and does not exceed the number of calculations. |
| multiprocessing: run_parameters | Block of parameters describing variations. supports variation of multiple parameters. In this case grid of parameters is created. | - |
| multiprocessing: run_parameters: name_of_variable_parameter | name of variable parameter. | Should be the same as name of parameter in configuration file. For density variation use "density" |
| multiprocessing: run_parameters: subclass_of_variable_parameter | name of parameters block. | Should be the same as name of block in configuration file. |
| multiprocessing: run_parameters: min_value | Minimal value of parameter. | According to parameter limitations |
| multiprocessing: run_parameters: max_value | Maximal value of parameter. | According to parameter limitations |
| multiprocessing: run_parameters: type_of_spacing | Which type of point spacing to use. Logarithmic and linear spacing is supported. | 2 possible values: "log" and "lin"|
| multiprocessing: run_parameters: num_bins | Number of bins in the grid. $num\_bins + 1$ points will be generated. | Positive integer |

### [Configuration file example](../data/input_test_multiproccessing.json):

**Bevare! This example config may contain parameters contradicting laws of physics.**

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
        "show_images": false,
        "save_report": true,
        "path_to_save": "result"
    },
    "multiprocessing": {
        "process_number": 0,
        "run_parameters": [
            {
                "name_of_variable_parameter": "num",
                "subclass_of_variable_parameter": "calc_misc",
                "min_value": 200,
                "max_value": 600,
                "type_of_spacing": "lin",
                "num_bins": 5
            },
            {
                "name_of_variable_parameter": "T",
                "subclass_of_variable_parameter": "fluid",
                "min_value": 77.4,
                "max_value": 150,
                "type_of_spacing": "log",
                "num_bins": 2
            }
        ]
    }
}
```
