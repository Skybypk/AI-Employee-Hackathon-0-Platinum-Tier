-- Platinum Tier Database Initialization
-- PostgreSQL schema for audit trail and metrics

-- Audit Log Table
CREATE TABLE IF NOT EXISTS audit_log (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    agent VARCHAR(100) NOT NULL,
    action VARCHAR(100) NOT NULL,
    task_id VARCHAR(100),
    result TEXT,
    metadata JSONB DEFAULT '{}'
);

-- Create index for fast queries
CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON audit_log(timestamp);
CREATE INDEX IF NOT EXISTS idx_audit_agent ON audit_log(agent);
CREATE INDEX IF NOT EXISTS idx_audit_task ON audit_log(task_id);

-- Task Metrics Table
CREATE TABLE IF NOT EXISTS task_metrics (
    id SERIAL PRIMARY KEY,
    task_id VARCHAR(100) UNIQUE NOT NULL,
    task_type VARCHAR(50) NOT NULL,
    status VARCHAR(50) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP WITH TIME ZONE,
    assigned_to VARCHAR(50),
    processing_time_seconds INTEGER,
    metadata JSONB DEFAULT '{}'
);

-- Create indexes
CREATE INDEX IF NOT EXISTS idx_task_status ON task_metrics(status);
CREATE INDEX IF NOT EXISTS idx_task_type ON task_metrics(task_type);
CREATE INDEX IF NOT EXISTS idx_task_created ON task_metrics(created_at);

-- Health Metrics Table
CREATE TABLE IF NOT EXISTS health_metrics (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    cpu_percent DECIMAL(5,2),
    memory_percent DECIMAL(5,2),
    disk_percent DECIMAL(5,2),
    service_status JSONB DEFAULT '{}',
    alerts JSONB DEFAULT '[]'
);

-- Create index
CREATE INDEX IF NOT EXISTS idx_health_timestamp ON health_metrics(timestamp);

-- Revenue Metrics Table (for CEO Dashboard)
CREATE TABLE IF NOT EXISTS revenue_metrics (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DECIMAL(15,2) NOT NULL,
    currency VARCHAR(10) DEFAULT 'USD',
    metadata JSONB DEFAULT '{}'
);

-- Create index
CREATE INDEX IF NOT EXISTS idx_revenue_timestamp ON revenue_metrics(timestamp);
CREATE INDEX IF NOT EXISTS idx_revenue_name ON revenue_metrics(metric_name);

-- Insert sample revenue data for demo
INSERT INTO revenue_metrics (metric_name, metric_value, metadata) VALUES
    ('monthly_recurring_revenue', 5000.00, '{"growth": 15.5}'),
    ('tasks_completed_today', 150.00, '{"avg_time": 45}'),
    ('cost_savings', 2500.00, '{"vs_human": true}'),
    ('api_calls_saved', 1000.00, '{"estimated_value": 500}')
ON CONFLICT DO NOTHING;
