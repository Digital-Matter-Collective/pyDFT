from matplotlib import pyplot as plt

from .consts import M_INV3_TO_ANGSTROM_INV3
from .results import EOSResults, LJGraphData, LJResults, Result


def plot_results(
    res: Result | LJResults | EOSResults,
    show: bool = True,
    save: bool = False,
    save_path: str = "",
) -> None:
    """Plots results of DFT, LJ and EOS calculations.
    Provided as example.

    Parameters
    ----------
    res : Result | LJResults | EOSResults
        results
    show : bool, optional
        override flag to show graphs dialog window, by default True
    save : bool, optional
        override flag to save graphs, by default False
    save_path : str, optional
        path to save graphs, by default ""
    """
    if isinstance(res, Result):
        plot_results_dft(res=res, show=show, save=save, save_path=save_path)
    elif isinstance(res, LJResults):
        plot_results_LJ(res=res, show=show, save=save, save_path=save_path)
    elif isinstance(res, EOSResults):
        plot_results_EOS(res=res, show=show, save=save, save_path=save_path)


def plot_pvt_graph(
    graph_data: LJGraphData,
    title: str,
    show: bool = True,
    save: bool = False,
    save_path: str = "_PVT",
) -> None:
    """Plots a single pressure-volume-temperature graph with
    experimental data.

    Parameters
    ----------
    graph_data : LJGraphData
        graph data with experimental points
    title : str
        graph title
    show : bool, optional
        override flag to show graphs dialog window, by default True
    save : bool, optional
        override flag to save graphs, by default False
    save_path : str, optional
        path to save graphs, by default "_PVT"
    """
    if graph_data.x_exp is None or graph_data.y_exp is None:
        raise ValueError("PVT graph requires experimental x and y data.")
    plt.scatter(
        graph_data.x_exp,
        graph_data.y_exp,
        marker='o',
        facecolors="none",
        edgecolors="orange",
        label=graph_data.legend_exp,
    )
    plt.plot(
        graph_data.x,
        graph_data.y,
        c="blue",
        label=graph_data.legend,
    )
    plt.title(title)
    plt.xlabel(graph_data.x_label)
    plt.ylabel(graph_data.y_label)
    plt.legend()
    if save:
        plt.savefig(save_path + ".png")
        plt.savefig(save_path + ".svg")
    if show:
        plt.show(block=True)
    plt.close()


def plot_results_dft(
    res: Result, show: bool = True, save: bool = False, save_path: str = ""
) -> None:
    """Plots results of DFT calculations. Provided as example.

    Parameters
    ----------
    res : Result | LJResults
        results
    show : bool, optional
        override flag to show graphs dialog window, by default True
    save : bool, optional
        override flag to save graphs, by default False
    save_path : str, optional
        path to save graphs, by default ""
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

    ax1.plot(
        (res.z[: res.z.shape[0] // 2] - res.z[0]) * 1e9,
        res.rho[: res.rho.shape[0] // 2] * M_INV3_TO_ANGSTROM_INV3,
    )
    ax1.set_title("Density")
    ax1.set_xlabel('z, nm')
    ax1.set_ylabel('rho, A^-3')

    ax2.semilogx(res.Omega)
    ax2.grid(True)
    ax2.set_title("Energy")
    ax2.set_xlabel('Iteration')
    ax2.set_ylabel('Omega-potential')

    plt.tight_layout()
    if save:
        plt.savefig(save_path + ".png")
        plt.savefig(save_path + ".svg")
    if show:
        plt.show(block=True)

    plt.close()


def plot_results_LJ(
    res: LJResults, show: bool = True, save: bool = False, save_path: str = ""
) -> None:
    """Plots results of LJ calculations. Provided as example.

    Parameters
    ----------
    res : Result | LJResults
        results
    show : bool, optional
        override flag to show graphs dialog window, by default True
    save : bool, optional
        override flag to save graphs, by default False
    save_path : str, optional
        path to save graphs, by default ""
    """
    for title in res.graphs_data.keys():
        match title:
            case "Objective function":
                plt.semilogy(
                    res.graphs_data[title].x,
                    res.graphs_data[title].y,
                    label=res.graphs_data[title].legend,
                )
                plt.title(title)
                plt.xlabel(res.graphs_data[title].x_label)
                plt.ylabel(res.graphs_data[title].y_label)
                plt.legend()

                if save:
                    plt.savefig(save_path + "_ObjF.png")
                    plt.savefig(save_path + "_ObjF.svg")
                if show:
                    plt.show(block=True)
                plt.close()
            case "PVT":
                plot_pvt_graph(
                    res.graphs_data[title],
                    title=title,
                    show=show,
                    save=save,
                    save_path=save_path + "_PVT",
                )
            case "Vapour":
                title_2 = "Liquid"

                fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))

                ax1.scatter(
                    res.graphs_data[title].x_exp,
                    res.graphs_data[title].y_exp,
                    marker='o',
                    facecolors="none",
                    edgecolors="orange",
                    label=res.graphs_data[title].legend_exp,
                )
                ax1.plot(
                    res.graphs_data[title].x,
                    res.graphs_data[title].y,
                    c="blue",
                    label=res.graphs_data[title].legend,
                )
                ax1.set_title(title)
                ax1.set_xlabel(res.graphs_data[title].x_label)
                ax1.set_ylabel(res.graphs_data[title].y_label)
                ax1.legend()

                ax2.scatter(
                    res.graphs_data[title_2].x_exp,
                    res.graphs_data[title_2].y_exp,
                    marker='o',
                    facecolors="none",
                    edgecolors="orange",
                    label=res.graphs_data[title_2].legend_exp,
                )
                ax2.plot(
                    res.graphs_data[title_2].x,
                    res.graphs_data[title_2].y,
                    c="blue",
                    label=res.graphs_data[title_2].legend,
                )
                ax2.set_title(title_2)
                ax2.set_xlabel(res.graphs_data[title_2].x_label)
                ax2.set_ylabel(res.graphs_data[title_2].y_label)
                ax2.legend()

                plt.tight_layout()
                if save:
                    plt.savefig(save_path + ".png")
                    plt.savefig(save_path + ".svg")
                if show:
                    plt.show(block=True)
                plt.close()


def plot_results_EOS(
    res: EOSResults, show: bool = True, save: bool = False, save_path: str = ""
) -> None:
    """Plots results of bulk EOS calculations.

    Parameters
    ----------
    res : EOSResults
        results
    show : bool, optional
        override flag to show graphs dialog window, by default True
    save : bool, optional
        override flag to save graphs, by default False
    save_path : str, optional
        path to save graphs, by default ""
    """
    for title in res.graphs_data.keys():
        match title:
            case "PVT":
                plot_pvt_graph(
                    res.graphs_data[title],
                    title=title,
                    show=show,
                    save=save,
                    save_path=save_path + "_PVT",
                )
