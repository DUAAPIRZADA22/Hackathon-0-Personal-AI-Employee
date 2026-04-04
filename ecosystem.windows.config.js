// PM2 Ecosystem Configuration for AI Employee - Windows
// This file defines all processes that run 24/7 on Windows

const path = require('path');

module.exports = {
  apps: [
    // ============================================
    // MAIN ORCHESTRATOR - Runs every 5 minutes
    // ============================================
    {
      name: 'ai-employee-orchestrator',
      script: path.join(__dirname, 'scripts', 'run_ai_employee.py'),
      args: '--daemon',
      interpreter: 'python',
      interpreter_args: '-u',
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
      error_file: path.join(__dirname, 'logs', 'pm2-orchestrator-error.log'),
      out_file: path.join(__dirname, 'logs', 'pm2-orchestrator-out.log'),
      log_file: path.join(__dirname, 'logs', 'pm2-orchestrator.log'),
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
      script: path.join(__dirname, 'scripts', 'watch_gmail.py'),
      args: '--daemon',
      interpreter: 'python',
      interpreter_args: '-u',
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
      error_file: path.join(__dirname, 'logs', 'pm2-gmail-error.log'),
      out_file: path.join(__dirname, 'logs', 'pm2-gmail-out.log'),
      log_file: path.join(__dirname, 'logs', 'pm2-gmail.log'),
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
      script: path.join(__dirname, 'scripts', 'watch_inbox.py'),
      args: '--daemon',
      interpreter: 'python',
      interpreter_args: '-u',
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
      error_file: path.join(__dirname, 'logs', 'pm2-file-watcher-error.log'),
      out_file: path.join(__dirname, 'logs', 'pm2-file-watcher-out.log'),
      log_file: path.join(__dirname, 'logs', 'pm2-file-watcher.log'),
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
      script: path.join(__dirname, 'scripts', 'ralph_wiggum_loop.py'),
      args: '--daemon',
      interpreter: 'python',
      interpreter_args: '-u',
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
      error_file: path.join(__dirname, 'logs', 'pm2-ralph-error.log'),
      out_file: path.join(__dirname, 'logs', 'pm2-ralph-out.log'),
      log_file: path.join(__dirname, 'logs', 'pm2-ralph.log'),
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
      script: path.join(__dirname, 'scripts', 'log_watcher.py'),
      args: '--daemon',
      interpreter: 'python',
      interpreter_args: '-u',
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
      error_file: path.join(__dirname, 'logs', 'pm2-log-watcher-error.log'),
      out_file: path.join(__dirname, 'logs', 'pm2-log-watcher-out.log'),
      log_file: path.join(__dirname, 'logs', 'pm2-log-watcher.log'),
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
      script: path.join(__dirname, 'scripts', 'scheduler_integration.py'),
      args: '--daemon',
      interpreter: 'python',
      interpreter_args: '-u',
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
      error_file: path.join(__dirname, 'logs', 'pm2-scheduler-error.log'),
      out_file: path.join(__dirname, 'logs', 'pm2-scheduler-out.log'),
      log_file: path.join(__dirname, 'logs', 'pm2-scheduler.log'),
      time: true,
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      restart_delay: 5000
    },

    // ============================================
    // VAULT WATCHER - Monitors vault directories
    // ============================================
    {
      name: 'vault-watcher',
      script: path.join(__dirname, 'scripts', 'filesystem_watcher.py'),
      args: '--daemon',
      interpreter: 'python',
      interpreter_args: '-u',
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
      error_file: path.join(__dirname, 'logs', 'pm2-vault-watcher-error.log'),
      out_file: path.join(__dirname, 'logs', 'pm2-vault-watcher-out.log'),
      log_file: path.join(__dirname, 'logs', 'pm2-vault-watcher.log'),
      time: true,
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      restart_delay: 5000
    },

    // ============================================
    // WATCHDOG - System health monitor
    // ============================================
    {
      name: 'watchdog',
      script: path.join(__dirname, 'scripts', 'watchdog.py'),
      args: '--daemon',
      interpreter: 'python',
      interpreter_args: '-u',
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
      error_file: path.join(__dirname, 'logs', 'pm2-watchdog-error.log'),
      out_file: path.join(__dirname, 'logs', 'pm2-watchdog-out.log'),
      log_file: path.join(__dirname, 'logs', 'pm2-watchdog.log'),
      time: true,
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      restart_delay: 5000
    },

    // ============================================
    // WHATSAPP WATCHER - Monitors WhatsApp messages
    // ============================================
    {
      name: 'whatsapp-watcher',
      script: path.join(__dirname, 'scripts', 'whatsapp_watcher.py'),
      args: '--daemon --interval 5',
      interpreter: 'python',
      interpreter_args: '-u',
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
      error_file: path.join(__dirname, 'logs', 'pm2-whatsapp-error.log'),
      out_file: path.join(__dirname, 'logs', 'pm2-whatsapp-out.log'),
      log_file: path.join(__dirname, 'logs', 'pm2-whatsapp.log'),
      time: true,
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      restart_delay: 5000
    },

    // ============================================
    // ORCHESTRATOR - Simplified name alias
    // ============================================
    {
      name: 'orchestrator',
      script: path.join(__dirname, 'scripts', 'run_ai_employee.py'),
      args: '--daemon',
      interpreter: 'python',
      interpreter_args: '-u',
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
      error_file: path.join(__dirname, 'logs', 'pm2-orchestrator-error.log'),
      out_file: path.join(__dirname, 'logs', 'pm2-orchestrator-out.log'),
      log_file: path.join(__dirname, 'logs', 'pm2-orchestrator.log'),
      time: true,
      merge_logs: true,
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      restart_delay: 4000
    }
  ]
};
