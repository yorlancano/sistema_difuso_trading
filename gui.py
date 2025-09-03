# gui.py
import tkinter as tk
from tkinter import ttk, messagebox
from fuzzy_trading import build_controller, evaluate
import matplotlib.pyplot as plt
import numpy as np
import skfuzzy as fuzz

class FuzzyTradingGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Fuzzy Trading Assistant")
        self.geometry("500x380")
        self.resizable(False, False)

        # Construir modelo
        self.model = build_controller()

        # Widgets
        self._create_widgets()

    def _create_widgets(self):
        pad = {'padx': 10, 'pady': 8}

        ttk.Label(self, text="Momentum (0-100)").grid(row=0, column=0, **pad, sticky='w')
        self.momentum = tk.DoubleVar(value=50)
        self.s_mom = ttk.Scale(self, from_=0, to=100, variable=self.momentum, orient='horizontal')
        self.s_mom.grid(row=0, column=1, sticky='we', **pad)

        ttk.Label(self, text="Volatility (0-100)").grid(row=1, column=0, **pad, sticky='w')
        self.volatility = tk.DoubleVar(value=30)
        self.s_vol = ttk.Scale(self, from_=0, to=100, variable=self.volatility, orient='horizontal')
        self.s_vol.grid(row=1, column=1, sticky='we', **pad)

        ttk.Label(self, text="Volume (0-100)").grid(row=2, column=0, **pad, sticky='w')
        self.volume = tk.DoubleVar(value=40)
        self.s_volu = ttk.Scale(self, from_=0, to=100, variable=self.volume, orient='horizontal')
        self.s_volu.grid(row=2, column=1, sticky='we', **pad)

        # Result label
        self.result_var = tk.StringVar(value="Presiona 'Evaluar' para obtener señal")
        ttk.Label(self, textvariable=self.result_var, font=('Helvetica', 12, 'bold')).grid(row=3, column=0, columnspan=2, **pad)

        # Buttons
        btn_frame = ttk.Frame(self)
        btn_frame.grid(row=4, column=0, columnspan=2, **pad)
        ttk.Button(btn_frame, text="Evaluar", command=self.on_evaluate).grid(row=0, column=0, padx=6)
        ttk.Button(btn_frame, text="Acerca", command=self.show_about).grid(row=0, column=1, padx=6)
        ttk.Button(btn_frame, text="Ejemplo 1", command=self.example1).grid(row=0, column=2, padx=6)

    def on_evaluate(self):
        # Ejecutar directamente (sin threading)
        self._compute_and_show()

    def _compute_and_show(self):
        m = self.momentum.get()
        v = self.volatility.get()
        volu = self.volume.get()
        crisp, label = evaluate(self.model, m, v, volu)
        text = f"Signal: {label} (valor: {crisp:.2f})"
        self.result_var.set(text)

        # Mostrar gráficas sincronizadas
        self._plot_membership(m, v, volu, crisp)

    def _plot_membership(self, momentum_val, volatility_val, volume_val, crisp_signal):
        # Universos
        x_momentum = np.arange(0, 101, 1)
        x_volatility = np.arange(0, 101, 1)
        x_volume = np.arange(0, 101, 1)
        x_signal = np.arange(-2, 3, 1)

        # Momentum
        momentum_bearish = fuzz.trapmf(x_momentum, [0, 0, 20, 40])
        momentum_neutral = fuzz.trimf(x_momentum, [30, 50, 70])
        momentum_bullish = fuzz.trapmf(x_momentum, [60, 80, 100, 100])

        # Volatility
        vol_low = fuzz.trapmf(x_volatility, [0, 0, 15, 35])
        vol_med = fuzz.trimf(x_volatility, [25, 50, 75])
        vol_high = fuzz.trapmf(x_volatility, [65, 85, 100, 100])

        # Volume
        volu_low = fuzz.trapmf(x_volume, [0, 0, 20, 40])
        volu_med = fuzz.trimf(x_volume, [30, 50, 70])
        volu_high = fuzz.trapmf(x_volume, [60, 80, 100, 100])

        # Signal
        sig_sell = fuzz.trimf(x_signal, [-2, -1, 0])
        sig_hold = fuzz.trimf(x_signal, [-1, 0, 1])
        sig_buy = fuzz.trimf(x_signal, [0, 1, 2])

        # --- Graficar en 2x2 ---
        fig, axs = plt.subplots(2, 2, figsize=(12, 8))

        # Momentum
        axs[0,0].plot(x_momentum, momentum_bearish, 'r', label='Bearish')
        axs[0,0].plot(x_momentum, momentum_neutral, 'g', label='Neutral')
        axs[0,0].plot(x_momentum, momentum_bullish, 'b', label='Bullish')
        axs[0,0].axvline(momentum_val, color='k', linestyle='--')
        axs[0,0].set_title("Momentum")
        axs[0,0].legend()

        # Volatility
        axs[0,1].plot(x_volatility, vol_low, 'r', label='Low')
        axs[0,1].plot(x_volatility, vol_med, 'g', label='Medium')
        axs[0,1].plot(x_volatility, vol_high, 'b', label='High')
        axs[0,1].axvline(volatility_val, color='k', linestyle='--')
        axs[0,1].set_title("Volatility")
        axs[0,1].legend()

        # Volume
        axs[1,0].plot(x_volume, volu_low, 'r', label='Low')
        axs[1,0].plot(x_volume, volu_med, 'g', label='Medium')
        axs[1,0].plot(x_volume, volu_high, 'b', label='High')
        axs[1,0].axvline(volume_val, color='k', linestyle='--')
        axs[1,0].set_title("Volume")
        axs[1,0].legend()

        # Signal
        axs[1,1].plot(x_signal, sig_sell, 'r', label='Sell')
        axs[1,1].plot(x_signal, sig_hold, 'g', label='Hold')
        axs[1,1].plot(x_signal, sig_buy, 'b', label='Buy')
        axs[1,1].axvline(crisp_signal, color='k', linestyle='--')
        axs[1,1].set_title("Signal")
        axs[1,1].legend()

        plt.tight_layout()
        plt.show()

    def show_about(self):
        messagebox.showinfo("Acerca", "Fuzzy Trading Assistant\nSistema difuso (skfuzzy) - Ejemplo académico.")

    def example1(self):
        self.momentum.set(85)
        self.volatility.set(20)
        self.volume.set(90)
        self.on_evaluate()

def run():
    app = FuzzyTradingGUI()
    app.mainloop()

if __name__ == '__main__':
    run()
