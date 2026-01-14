"use client";

import * as React from "react";
import { Check, Clock, Edit2, Trash2, Flag, Tag } from "lucide-react";
import { cn } from "@/lib/utils";
import { Task } from "@/types";

interface TaskCardProps {
  task: Task;
  onToggle: (id: string) => void;
  onEdit: (task: Task) => void;
  onDelete: (id: string) => void;
  isOptimistic?: boolean;
}

export function TaskCard({
  task,
  onToggle,
  onEdit,
  onDelete,
  isOptimistic = false,
}: TaskCardProps) {
  const isOverdue =
    task.due_date && new Date(task.due_date) < new Date() && !task.completed;

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString();
  };

  const priorityColors = {
    low: "bg-blue-50 text-blue-600",
    medium: "bg-yellow-50 text-yellow-600",
    high: "bg-red-50 text-red-600",
  };

  const categoryColors = {
    work: "bg-indigo-50 text-indigo-600",
    personal: "bg-green-50 text-green-600",
    home: "bg-orange-50 text-orange-600",
    health: "bg-pink-50 text-pink-600",
    shopping: "bg-purple-50 text-purple-600",
    others: "bg-gray-50 text-gray-600",
  };

  return (
    <div
      className={cn(
        "group relative p-4 border border-gray-200 rounded-lg bg-white transition-all duration-200",
        "hover:shadow-md hover:border-primary-200",
        task.completed && "opacity-60",
        isOptimistic && "opacity-70"
      )}
    >
      <div className="flex items-start gap-3">
        {/* Checkbox */}
        <button
          onClick={() => onToggle(task.id)}
          className={cn(
            "flex-shrink-0 w-5 h-5 rounded border-2 flex items-center justify-center transition-all duration-150",
            task.completed
              ? "bg-green-500 border-green-500 text-white"
              : "border-gray-300 hover:border-primary-500",
            isOptimistic && "animate-pulse"
          )}
          aria-label={task.completed ? "Mark as incomplete" : "Mark as complete"}
          disabled={isOptimistic}
        >
          {task.completed && <Check className="w-3 h-3" />}
        </button>

        {/* Content */}
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 mb-1">
             <h3
              className={cn(
                "font-medium text-gray-900 transition-all",
                task.completed && "line-through text-gray-500"
              )}
            >
              {task.title}
            </h3>
            {/* Priority Badge */}
            <span className={cn("px-1.5 py-0.5 rounded text-[10px] uppercase font-bold flex items-center gap-1", priorityColors[task.priority || 'medium'])}>
              <Flag className="w-2.5 h-2.5" />
              {task.priority || 'medium'}
            </span>
          </div>
         
          {task.description && (
            <p
              className={cn(
                "mt-0.5 text-sm text-gray-500 line-clamp-2",
                task.completed && "line-through"
              )}
            >
              {task.description}
            </p>
          )}

          {/* Metadata */}
          <div className="mt-2.5 flex items-center gap-2 flex-wrap">
            {/* Category */}
            <span className={cn("inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium", categoryColors[task.category || 'others'])}>
              <Tag className="w-3 h-3" />
              {task.category || 'others'}
            </span>

            {/* Due date */}
            {task.due_date && (
              <span
                className={cn(
                  "inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium",
                  isOverdue
                    ? "bg-red-50 text-red-600"
                    : task.completed
                    ? "bg-gray-100 text-gray-500"
                    : "bg-amber-50 text-amber-600"
                )}
              >
                <Clock className="w-3 h-3" />
                {isOverdue ? "Overdue" : formatDate(task.due_date)}
              </span>
            )}
          </div>
        </div>

        {/* Actions */}
        <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
          <button
            onClick={() => onEdit(task)}
            className="p-1.5 text-gray-400 hover:text-primary-600 hover:bg-primary-50 rounded transition-colors"
          >
            <Edit2 className="w-4 h-4" />
          </button>
          <button
            onClick={() => onDelete(task.id)}
            className="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded transition-colors"
          >
            <Trash2 className="w-4 h-4" />
          </button>
        </div>
      </div>
    </div>
  );
}
