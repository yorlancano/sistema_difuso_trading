# fuzzy_trading.py
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

def build_controller():
    # Antecedentes
    momentum = ctrl.Antecedent(np.arange(0, 101, 1), 'momentum')
    volatility = ctrl.Antecedent(np.arange(0, 101, 1), 'volatility')
    volume = ctrl.Antecedent(np.arange(0, 101, 1), 'volume')

    # Consecuente
    signal = ctrl.Consequent(np.arange(-2, 3, 1), 'signal')

    # Memberships - Momentum
    momentum['bearish'] = fuzz.trapmf(momentum.universe, [0, 0, 20, 40])
    momentum['neutral'] = fuzz.trimf(momentum.universe, [30, 50, 70])
    momentum['bullish'] = fuzz.trapmf(momentum.universe, [60, 80, 100, 100])

    # Volatility
    volatility['low'] = fuzz.trapmf(volatility.universe, [0, 0, 15, 35])
    volatility['medium'] = fuzz.trimf(volatility.universe, [25, 45, 65])
    volatility['high'] = fuzz.trapmf(volatility.universe, [55, 75, 100, 100])

    # Volume
    volume['low'] = fuzz.trapmf(volume.universe, [0, 0, 20, 40])
    volume['normal'] = fuzz.trimf(volume.universe, [30, 50, 70])
    volume['high'] = fuzz.trapmf(volume.universe, [60, 80, 100, 100])

    # Signal
    signal['strong_sell'] = fuzz.trimf(signal.universe, [-2, -2, -1])
    signal['sell'] = fuzz.trimf(signal.universe, [-2, -1, 0])
    signal['hold'] = fuzz.trimf(signal.universe, [-1, 0, 1])
    signal['buy'] = fuzz.trimf(signal.universe, [0, 1, 2])
    signal['strong_buy'] = fuzz.trimf(signal.universe, [1, 2, 2])

    # Reglas
    rules = []
    rules.append(ctrl.Rule(momentum['bullish'] & volatility['low'] & volume['high'], signal['strong_buy']))
    rules.append(ctrl.Rule(momentum['bullish'] & volatility['medium'], signal['buy']))
    rules.append(ctrl.Rule(momentum['neutral'] & volatility['low'], signal['hold']))
    rules.append(ctrl.Rule(momentum['bearish'] & volume['low'], signal['sell']))
    rules.append(ctrl.Rule(momentum['bearish'] & volatility['high'], signal['strong_sell']))
    # Extras
    rules.append(ctrl.Rule(momentum['bullish'] & volume['normal'] & volatility['low'], signal['buy']))
    rules.append(ctrl.Rule(momentum['neutral'] & volume['high'] & volatility['medium'], signal['buy']))
    rules.append(ctrl.Rule(volatility['high'] & momentum['neutral'], signal['sell']))

    # Construir sistema (pero no simulador todavía)
    trading_ctrl = ctrl.ControlSystem(rules)

    return {
        'ctrl': trading_ctrl,
        'momentum': momentum,
        'volatility': volatility,
        'volume': volume,
        'signal': signal
    }

def evaluate(model, momentum_value, volatility_value, volume_value):
    # Crear un simulador nuevo en cada evaluación
    sim = ctrl.ControlSystemSimulation(model['ctrl'])
    sim.input['momentum'] = float(momentum_value)
    sim.input['volatility'] = float(volatility_value)
    sim.input['volume'] = float(volume_value)

    sim.compute()

    # Validación por si no se genera la salida
    if 'signal' not in sim.output:
        return 0.0, 'HOLD'

    crisp = sim.output['signal']

    # Mapear a etiqueta
    if crisp <= -1.5:
        label = 'STRONG SELL'
    elif crisp <= -0.5:
        label = 'SELL'
    elif crisp <= 0.5:
        label = 'HOLD'
    elif crisp <= 1.5:
        label = 'BUY'
    else:
        label = 'STRONG BUY'
    return crisp, label

if __name__ == '__main__':
    model = build_controller()
    c, lbl = evaluate(model, momentum_value=75, volatility_value=20, volume_value=80)
    print("Resultado crisp:", c, "Etiqueta:", lbl)
