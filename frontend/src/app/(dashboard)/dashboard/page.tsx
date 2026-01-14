"use client";

import * as React from "react";
import { 
  CheckCircle2, 
  Circle, 
  Clock, 
  TrendingUp, 
  AlertCircle,
  Calendar,
  Layers,
  CheckCircle
} from "lucide-react";
import { useTasks } from "@/contexts/TaskContext";
import { Card } from "@/components/ui/Card";
import Link from "next/link";
import { cn } from "@/lib/utils";

export default function DashboardPage() {
  const { tasks, loading } = useTasks();

  const stats = React.useMemo(() => {
    const total = tasks.length;
    const completed = tasks.filter(t => t.completed).length;
    const active = total - completed;
    const high = tasks.filter(t => t.priority === 'high' && !t.completed).length;
    const medium = tasks.filter(t => t.priority === 'medium' && !t.completed).length;
    const low = tasks.filter(t => t.priority === 'low' && !t.completed).length;
    const overdue = tasks.filter(t => t.due_date && new Date(t.due_date) < new Date() && !t.completed).length;
    const completionRate = total > 0 ? Math.round((completed / total) * 100) : 0;

    return { total, completed, active, high, medium, low, overdue, completionRate };
  }, [tasks]);

  if (loading) return <div className="p-8 text-center text-gray-400">Loading Dashboard...</div>;

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-gray-900 tracking-tight">Daily Overview</h1>
          <p className="text-gray-500 mt-1">Great job! You have completed {stats.completionRate}% of your tasks.</p>
        </div>
        <div className="flex items-center gap-2 px-4 py-2 bg-white rounded-full border border-gray-100 shadow-sm text-sm font-medium text-gray-600">
           <Calendar className="w-4 h-4 text-blue-500" />
           {new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard title="Total" value={stats.total} icon={Layers} color="text-indigo-600" bgColor="bg-indigo-50" />
        <StatCard title="Done" value={stats.completed} icon={CheckCircle2} color="text-green-600" bgColor="bg-green-50" />
        <StatCard title="Pending" value={stats.active} icon={Clock} color="text-amber-600" bgColor="bg-amber-50" />
        <StatCard title="Urgent" value={stats.high} icon={AlertCircle} color="text-red-600" bgColor="bg-red-50" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-1 space-y-6">
          <Card className="p-6">
            <h3 className="text-lg font-bold mb-6 flex items-center gap-2">
               <TrendingUp className="w-5 h-5 text-blue-500" />
               Completion
            </h3>
            <div className="flex flex-col items-center">
               <div className="relative w-40 h-40">
                  <svg className="w-full h-full -rotate-90" viewBox="0 0 36 36">
                    <circle className="text-gray-100 stroke-current" strokeWidth="3" fill="none" r="16" cx="18" cy="18" />
                    <circle className="text-blue-500 stroke-current transition-all duration-1000" strokeWidth="3" strokeDasharray={`${stats.completionRate}, 100`} strokeLinecap="round" fill="none" r="16" cx="18" cy="18" />
                  </svg>
                  <div className="absolute inset-0 flex flex-col items-center justify-center">
                    <span className="text-3xl font-black text-gray-900">{stats.completionRate}%</span>
                  </div>
               </div>
               <p className="mt-6 text-sm text-center text-gray-500 font-medium italic">
                  Keep going! Almost there.
               </p>
            </div>
          </Card>

          <Card className="p-6">
            <h3 className="text-lg font-bold mb-6">Priorities</h3>
            <div className="space-y-4">
               <PriorityBar label="High" count={stats.high} total={stats.total} color="bg-red-500" />
               <PriorityBar label="Medium" count={stats.medium} total={stats.total} color="bg-amber-500" />
               <PriorityBar label="Low" count={stats.low} total={stats.total} color="bg-blue-500" />
            </div>
          </Card>
        </div>

        <div className="lg:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-bold text-gray-900 uppercase tracking-tighter">Recent</h2>
            <Link href="/tasks" className="text-sm font-bold text-blue-600 hover:text-blue-700 underline">View all</Link>
          </div>
          <div className="bg-white border border-gray-100 rounded-2xl shadow-sm overflow-hidden min-h-[400px]">
            {tasks.length === 0 ? (
              <div className="flex flex-col items-center justify-center h-full p-8 text-center text-gray-400 font-medium">No tasks found.</div>
            ) : (
              <div className="divide-y divide-gray-50">
                {tasks.slice(0, 6).map(task => (
                  <div key={task.id} className="p-4 flex items-center justify-between hover:bg-gray-50/50">
                    <div className="flex items-center gap-4">
                       <div className={cn("p-2 rounded-lg", task.completed ? "bg-green-50 text-green-500" : "bg-gray-50 text-gray-400")}>
                          {task.completed ? <CheckCircle className="w-5 h-5" /> : <Circle className="w-5 h-5" />}
                       </div>
                       <div>
                          <p className={cn("font-bold text-sm", task.completed ? "text-gray-400 line-through" : "text-gray-900")}>{task.title}</p>
                          <p className="text-[10px] text-gray-400 uppercase font-black tracking-widest mt-0.5">{task.category}</p>
                       </div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

function StatCard({ title, value, icon: Icon, color, bgColor }: any) {
  return (
    <Card className="p-6 border-none shadow-sm bg-white">
      <div className="flex items-start justify-between">
        <div>
           <p className="text-xs text-gray-400 font-bold uppercase tracking-widest mb-1">{title}</p>
           <p className="text-3xl font-black text-gray-900 leading-none">{value}</p>
        </div>
        <div className={cn("p-2.5 rounded-xl", bgColor, color)}>
          <Icon className="w-6 h-6" />
        </div>
      </div>
    </Card>
  );
}

function PriorityBar({ label, count, total, color }: any) {
  const percentage = total > 0 ? (count / total) * 100 : 0;
  return (
    <div className="space-y-1.5">
       <div className="flex justify-between text-[10px] font-black uppercase tracking-widest">
          <span className="text-gray-400">{label}</span>
          <span className="text-gray-900">{count}</span>
       </div>
       <div className="h-2 w-full bg-gray-100 rounded-full overflow-hidden">
          <div className={cn("h-full", color)} style={{ width: `${percentage}%` }} />
       </div>
    </div>
  );
}
