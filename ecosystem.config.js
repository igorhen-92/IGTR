module.exports = {
  apps: [
    {
      name: "igtr_dashboard",
      script: "uvicorn",
      args: "src.dashboard.app:app --host 0.0.0.0 --port 8000 --reload",
      interpreter: "python",
      instances: 1,
      autorestart: true,
      watch: false,
      max_memory_restart: "1G",
      env: {
        NODE_ENV: "production",
      }
    },
    {
      name: "igtr_workforce_agents",
      script: "scripts/pipeline_runner.py", 
      args: "--run_all --env SOVEREIGN",
      interpreter: "python",
      instances: 30, // 30 Agentes Polimórficos em cluster
      exec_mode: "fork",
      autorestart: true,
      watch: false,
      max_memory_restart: "500M", // Hard Limit do psutil
      env: {
        NODE_ENV: "production",
      }
    }
  ]
};
