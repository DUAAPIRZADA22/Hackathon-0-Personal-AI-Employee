// PM2 Ecosystem Configuration for AI Employee
// This file defines all processes that run 24/7

module.exports = {
  apps: [
    // ============================================
    // MAIN ORCHESTRATOR - Runs every 5 minutes
    // ============================================
    {
      name: 'ai-employee-orchestrator',
      script: './scripts/run_ai_employee.py',
      args: '--daemon',
      cwd: '/home/ubuntu/AI_Employee',
      interpreter: 'python3',
      interpreter_args: '--u',
      watch: false,
      instances: 1,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s',
      max_memory_restart: '500M',
      env: {
        NODE_ENV: 'production',
        PYTHONUNBUFFERED: '1'
      },
      error_file: './logs/pm2-orchestrator-error.log',
      out_file: './logs/pm2-orchestrator-out.log',
      log_file: './logs/pm2-orchestrator.log',
      time: true,
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      restart_delay: 4000
    },

    // ============================================
    // GMAIL WATCHER - Monitors Gmail continuously
    // ============================================
    {
      name: 'gmail-watcher',
      script: './scripts/watch_gmail.py',
      args: '--daemon',
      cwd: '/home/ubuntu/AI_Employee',
      interpreter: 'python3',
      interpreter_args: '--u',
      watch: false,
      instances: 1,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s',
      max_memory_restart: '300M',
      env: {
        NODE_ENV: 'production',
        PYTHONUNBUFFERED: '1'
      },
      error_file: './logs/pm2-gmail-error.log',
      out_file: './logs/pm2-gmail-out.log',
      log_file: './logs/pm2-gmail.log',
      time: true,
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      restart_delay: 5000
    },

    // ============================================
    // FILE WATCHER - Monitors vault inbox
    // ============================================
    {
      name: 'file-watcher',
      script: './scripts/watch_inbox.py',
      args: '--daemon',
      cwd: '/home/ubuntu/AI_Employee',
      interpreter: 'python3',
      interpreter_args: '--u',
      watch: false,
      instances: 1,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s',
      max_memory_restart: '300M',
      env: {
        NODE_ENV: 'production',
        PYTHONUNBUFFERED: '1'
      },
      error_file: './logs/pm2-file-watcher-error.log',
      out_file: './logs/pm2-file-watcher-out.log',
      log_file: './logs/pm2-file-watcher.log',
      time: true,
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      restart_delay: 5000
    },

    // ============================================
    // RALPH WIGGUM LOOP - Autonomous chaining
    // ============================================
    {
      name: 'ralph-wiggum-loop',
      script: './scripts/ralph_wiggum_loop.py',
      args: '--daemon',
      cwd: '/home/ubuntu/AI_Employee',
      interpreter: 'python3',
      interpreter_args: '--u',
      watch: false,
      instances: 1,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s',
      max_memory_restart: '400M',
      env: {
        NODE_ENV: 'production',
        PYTHONUNBUFFERED: '1'
      },
      error_file: './logs/pm2-ralph-error.log',
      out_file: './logs/pm2-ralph-out.log',
      log_file: './logs/pm2-ralph.log',
      time: true,
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      restart_delay: 6000
    },

    // ============================================
    // LOG WATCHER - Monitors logs for issues
    // ============================================
    {
      name: 'log-watcher',
      script: './scripts/log_watcher.py',
      args: '--daemon',
      cwd: '/home/ubuntu/AI_Employee',
      interpreter: 'python3',
      interpreter_args: '--u',
      watch: false,
      instances: 1,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s',
      max_memory_restart: '200M',
      env: {
        NODE_ENV: 'production',
        PYTHONUNBUFFERED: '1'
      },
      error_file: './logs/pm2-log-watcher-error.log',
      out_file: './logs/pm2-log-watcher-out.log',
      log_file: './logs/pm2-log-watcher.log',
      time: true,
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      restart_delay: 5000
    },

    // ============================================
    // SCHEDULER INTEGRATION - Background scheduler
    // ============================================
    {
      name: 'scheduler-integration',
      script: './scripts/scheduler_integration.py',
      args: '--daemon',
      cwd: '/home/ubuntu/AI_Employee',
      interpreter: 'python3',
      interpreter_args: '--u',
      watch: false,
      instances: 1,
      autorestart: true,
      max_restarts: 10,
      min_uptime: '10s',
      max_memory_restart: '300M',
      env: {
        NODE_ENV: 'production',
        PYTHONUNBUFFERED: '1'
      },
      error_file: './logs/pm2-scheduler-error.log',
      out_file: './logs/pm2-scheduler-out.log',
      log_file: './logs/pm2-scheduler.log',
      time: true,
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      restart_delay: 5000
    }
  ],

  // ============================================
  // PM2 Configuration
  // ============================================
  deploy: {
    production: {
      user: 'ubuntu',
      host: 'localhost',
      ref: 'origin/main',
      repo: 'https://github.com/DUAAPIRZADA22/HACKATHON-0.git',
      path: '/home/ubuntu/AI_Employee',
      'post-deploy': 'npm install && pm2 reload ecosystem.config.js --env production'
    }
  }
};
