'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge, Button, Progress } from '@/components/ui/badge'
import { 
  Activity, Server, Cloud, CheckCircle, AlertCircle, Clock, 
  TrendingUp, DollarSign, Mail, MessageSquare, Calendar, Shield
} from 'lucide-react'

// Types
interface ServiceStatus {
  name: string
  status: 'running' | 'stopped' | 'error'
  pid?: number
  uptime?: string
}

interface SystemHealth {
  cpu: number
  memory: number
  disk: number
}

interface Task {
  id: string
  type: string
  status: string
  created_at: string
  assigned_to: string
}

interface AuditEntry {
  timestamp: string
  agent: string
  action: string
  task_id: string
  result: string
}

interface RevenueMetric {
  name: string
  value: number
  change: number
  currency: string
}

// Mock data (in production, fetch from API)
const mockServices: ServiceStatus[] = [
  { name: 'Cloud Agent', status: 'running', pid: 1234, uptime: '2h 15m' },
  { name: 'Local Agent', status: 'running', pid: 1235, uptime: '2h 14m' },
  { name: 'Cloud Sync', status: 'running', pid: 1236, uptime: '2h 15m' },
  { name: 'Health Monitor', status: 'running', pid: 1237, uptime: '2h 15m' },
  { name: 'Sync MCP', status: 'running', pid: 1238, uptime: '2h 14m' },
  { name: 'Health MCP', status: 'running', pid: 1239, uptime: '2h 14m' },
]

const mockHealth: SystemHealth = {
  cpu: 23,
  memory: 45,
  disk: 62,
}

const mockTasks: Task[] = [
  { id: 'email-20250301120000', type: 'email_triage', status: 'completed', created_at: '2025-03-01T12:00:00', assigned_to: 'cloud' },
  { id: 'social-twitter-20250301120500', type: 'social_draft', status: 'awaiting_approval', created_at: '2025-03-01T12:05:00', assigned_to: 'local' },
  { id: 'schedule-20250301121000', type: 'scheduled_task', status: 'pending', created_at: '2025-03-01T12:10:00', assigned_to: 'cloud' },
  { id: 'payment-20250301121500', type: 'payment', status: 'approved', created_at: '2025-03-01T12:15:00', assigned_to: 'local' },
]

const mockAuditLog: AuditEntry[] = [
  { timestamp: '2025-03-01T12:30:00', agent: 'local-agent-001', action: 'APPROVE', task_id: 'payment-20250301121500', result: 'Approved' },
  { timestamp: '2025-03-01T12:25:00', agent: 'cloud-agent-001', action: 'EMAIL_SEND', task_id: 'email-20250301120000', result: 'Sent' },
  { timestamp: '2025-03-01T12:20:00', agent: 'local-agent-001', action: 'WHATSAPP_SEND', task_id: 'whatsapp-20250301115000', result: 'Delivered' },
  { timestamp: '2025-03-01T12:15:00', agent: 'cloud-agent-001', action: 'COMPLETED', task_id: 'social-20250301110000', result: 'Published' },
]

const mockRevenue: RevenueMetric[] = [
  { name: 'Monthly Recurring Revenue', value: 5000, change: 15.5, currency: 'USD' },
  { name: 'Tasks Completed Today', value: 150, change: 8.2, currency: '' },
  { name: 'Cost Savings', value: 2500, change: 22.0, currency: 'USD' },
  { name: 'API Calls Saved', value: 1000, change: 12.5, currency: '' },
]

function getStatusBadge(status: string) {
  switch (status) {
    case 'running':
    case 'completed':
    case 'approved':
      return <Badge variant="success">{status}</Badge>
    case 'stopped':
    case 'failed':
    case 'rejected':
      return <Badge variant="error">{status}</Badge>
    case 'pending':
    case 'awaiting_approval':
      return <Badge variant="warning">{status.replace('_', ' ')}</Badge>
    default:
      return <Badge variant="info">{status}</Badge>
  }
}

function getHealthStatus(value: number) {
  if (value > 90) return 'error'
  if (value > 70) return 'warning'
  return 'success'
}

export default function Dashboard() {
  const [services, setServices] = useState<ServiceStatus[]>(mockServices)
  const [health, setHealth] = useState<SystemHealth>(mockHealth)
  const [tasks, setTasks] = useState<Task[]>(mockTasks)
  const [auditLog, setAuditLog] = useState<AuditEntry[]>(mockAuditLog)
  const [revenue, setRevenue] = useState<RevenueMetric[]>(mockRevenue)
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date())

  // Simulate real-time updates
  useEffect(() => {
    const interval = setInterval(() => {
      setHealth(prev => ({
        cpu: Math.min(100, Math.max(10, prev.cpu + (Math.random() - 0.5) * 10)),
        memory: Math.min(100, Math.max(20, prev.memory + (Math.random() - 0.5) * 5)),
        disk: prev.disk,
      }))
      setLastUpdate(new Date())
    }, 5000)

    return () => clearInterval(interval)
  }, [])

  return (
    <div className="min-h-screen bg-background p-8">
      {/* Header */}
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-4xl font-bold tracking-tight">Platinum Dashboard</h1>
          <p className="text-muted-foreground mt-1">
            Personal AI Employee - Multi-Agent System Monitor
          </p>
        </div>
        <div className="flex items-center gap-4">
          <Badge variant="info">
            <Activity className="w-3 h-3 mr-1" />
            Last update: {lastUpdate.toLocaleTimeString()}
          </Badge>
          <Button>Refresh</Button>
        </div>
      </div>

      {/* System Health Row */}
      <div className="grid gap-4 md:grid-cols-3 mb-8">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">CPU Usage</CardTitle>
            <Activity className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{health.cpu.toFixed(1)}%</div>
            <Progress value={health.cpu} className="mt-2" />
            <p className="text-xs text-muted-foreground mt-1">
              Status: {getHealthStatus(health.cpu) === 'success' ? 'Normal' : getHealthStatus(health.cpu) === 'warning' ? 'Elevated' : 'Critical'}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Memory Usage</CardTitle>
            <Server className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{health.memory.toFixed(1)}%</div>
            <Progress value={health.memory} className="mt-2" />
            <p className="text-xs text-muted-foreground mt-1">
              Status: {getHealthStatus(health.memory) === 'success' ? 'Normal' : getHealthStatus(health.memory) === 'warning' ? 'Elevated' : 'Critical'}
            </p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">Disk Usage</CardTitle>
            <Cloud className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">{health.disk.toFixed(1)}%</div>
            <Progress value={health.disk} className="mt-2" />
            <p className="text-xs text-muted-foreground mt-1">
              {100 - health.disk}% free space remaining
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Services Status */}
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <Server className="w-5 h-5" />
            Service Status
          </CardTitle>
          <CardDescription>Real-time status of all Platinum Tier services</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-3 md:grid-cols-2 lg:grid-cols-3">
            {services.map((service) => (
              <div key={service.name} className="flex items-center justify-between p-3 border rounded-lg">
                <div>
                  <p className="font-medium">{service.name}</p>
                  <p className="text-xs text-muted-foreground">
                    PID: {service.pid} • Uptime: {service.uptime}
                  </p>
                </div>
                {getStatusBadge(service.status)}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Main Content Grid */}
      <div className="grid gap-8 lg:grid-cols-2">
        {/* Active Tasks */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Clock className="w-5 h-5" />
              Active Tasks
            </CardTitle>
            <CardDescription>Current tasks being processed by agents</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {tasks.map((task) => (
                <div key={task.id} className="flex items-center justify-between p-3 border rounded-lg">
                  <div className="flex items-center gap-3">
                    {task.type === 'email_triage' && <Mail className="w-4 h-4 text-blue-500" />}
                    {task.type === 'social_draft' && <MessageSquare className="w-4 h-4 text-purple-500" />}
                    {task.type === 'scheduled_task' && <Calendar className="w-4 h-4 text-green-500" />}
                    {task.type === 'payment' && <DollarSign className="w-4 h-4 text-yellow-500" />}
                    <div>
                      <p className="font-medium text-sm">{task.id}</p>
                      <p className="text-xs text-muted-foreground">
                        {task.type} • {task.assigned_to}
                      </p>
                    </div>
                  </div>
                  {getStatusBadge(task.status)}
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Audit Trail */}
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Shield className="w-5 h-5" />
              Audit Trail
            </CardTitle>
            <CardDescription>Recent actions logged by all agents</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {auditLog.map((entry, index) => (
                <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                  <div>
                    <p className="font-medium text-sm">{entry.action}</p>
                    <p className="text-xs text-muted-foreground">
                      {entry.agent} • {new Date(entry.timestamp).toLocaleTimeString()}
                    </p>
                  </div>
                  <Badge variant="info">{entry.result}</Badge>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      {/* CEO Dashboard - Revenue Metrics */}
      <Card className="mt-8">
        <CardHeader>
          <CardTitle className="flex items-center gap-2">
            <TrendingUp className="w-5 h-5" />
            CEO Dashboard - Revenue Metrics
          </CardTitle>
          <CardDescription>Key business metrics and ROI tracking</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
            {revenue.map((metric) => (
              <div key={metric.name} className="p-4 border rounded-lg">
                <p className="text-sm text-muted-foreground">{metric.name}</p>
                <p className="text-2xl font-bold mt-1">
                  {metric.currency}{metric.value.toLocaleString()}
                </p>
                <div className="flex items-center mt-2">
                  <TrendingUp className={`w-4 h-4 ${metric.change >= 0 ? 'text-green-500' : 'text-red-500'}`} />
                  <span className={`text-sm ml-1 ${metric.change >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                    {metric.change >= 0 ? '+' : ''}{metric.change}%
                  </span>
                  <span className="text-xs text-muted-foreground ml-2">vs last period</span>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Work Zone Status */}
      <div className="grid gap-8 lg:grid-cols-2 mt-8">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <Cloud className="w-5 h-5" />
              Cloud Agent Work Zone
            </CardTitle>
            <CardDescription>Email triage, social drafts, scheduling</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Emails triaged today</span>
                <span className="font-medium">47</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Social drafts created</span>
                <span className="font-medium">12</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Tasks scheduled</span>
                <span className="font-medium">8</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Pending local approval</span>
                <span className="font-medium text-yellow-500">3</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center gap-2">
              <CheckCircle className="w-5 h-5" />
              Local Agent Work Zone
            </CardTitle>
            <CardDescription>Approvals, WhatsApp, payments, final actions</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>Tasks approved today</span>
                <span className="font-medium">23</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>WhatsApp messages sent</span>
                <span className="font-medium">15</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Payments processed</span>
                <span className="font-medium">5</span>
              </div>
              <div className="flex justify-between text-sm">
                <span>Auto-approved (pattern)</span>
                <span className="font-medium text-green-500">18</span>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
