module.exports = {
  "apps": [
    {
      "name": "igtr_dashboard",
      "script": "uvicorn",
      "args": "src.dashboard.app:app --host 0.0.0.0 --port 8000 --reload",
      "interpreter": "python",
      "instances": 1,
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "1G",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "orchestrator_queue",
      "script": "scripts/endless_evolution_queue.py",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "200M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_quantresearch",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity QuantResearch",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_portfoliomanager",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity PortfolioManager",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_riskmanager",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity RiskManager",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_microstructure",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity Microstructure",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_behavioralfinance",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity BehavioralFinance",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_executionspecialist",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity ExecutionSpecialist",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_macroanalyst",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity MacroAnalyst",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_aistrategy",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity AIStrategy",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_hedgefundsimulator",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity HedgeFundSimulator",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_proprietarytrader",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity ProprietaryTrader",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_derivativespricing",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity DerivativesPricing",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_statisticalarbitrage",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity StatisticalArbitrage",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_volatilitysurface",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity VolatilitySurface",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_liquidityprovider",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity LiquidityProvider",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_orderbookdynamics",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity OrderBookDynamics",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_darkpoolsimulator",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity DarkPoolSimulator",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_highfrequency",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity HighFrequency",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_machinelearningensemble",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity MachineLearningEnsemble",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_reinforcementlearning",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity ReinforcementLearning",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_alternativedata",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity AlternativeData",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_sentimentanalysis",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity SentimentAnalysis",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_newsflow",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity NewsFlow",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_globalmacro",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity GlobalMacro",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_fixedincome",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity FixedIncome",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_commodity",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity Commodity",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_fx",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity FX",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_regulatorycompliance",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity RegulatoryCompliance",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_capitalallocation",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity CapitalAllocation",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_stresstest",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity StressTest",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    },
    {
      "name": "agent_tailrisk",
      "script": "scripts/worker_runner.py",
      "args": "--run_all --env SOVEREIGN --agent_identity TailRisk",
      "interpreter": "python",
      "instances": 1,
      "exec_mode": "fork",
      "autorestart": true,
      "watch": false,
      "max_memory_restart": "500M",
      "env": {
        "NODE_ENV": "production"
      }
    }
  ]
};