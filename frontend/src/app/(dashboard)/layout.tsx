"use client";

import { ReactNode, useState, useEffect } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  LayoutDashboard,
  CheckSquare,
  Settings,
  Menu,
  X,
  ChevronLeft,
  ChevronRight,
  LogOut,
  User,
  Search
} from "lucide-react";
import { cn } from "@/lib/utils";
import { TaskProvider } from "@/contexts/TaskContext";

const navItems = [
  { icon: LayoutDashboard, label: "Dashboard", href: "/dashboard" },
  { icon: CheckSquare, label: "Tasks", href: "/tasks" },
  { icon: Settings, label: "Settings", href: "/settings" },
];

import { ChatPanel } from '@/components/chat/ChatPanel';
import { authApi } from '@/lib/api';

export default function DashboardLayout({
  children,
}: {
  children: ReactNode;
}) {
  const pathname = usePathname();
  const router = useRouter();
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [isLoaded, setIsLoaded] = useState(false);
  const [userId, setUserId] = useState<string | null>(null);

  // Persistence for sidebar & user fetching
  useEffect(() => {
    const saved = localStorage.getItem("sidebar_open");
    if (saved !== null) {
      setSidebarOpen(saved === "true");
    }

    // Fetch current user ID for chat
    const fetchUser = async () => {
      try {
        const user = await authApi.getUser();
        if (user && user.id) {
          setUserId(user.id.toString());
        }
      } catch (err) {
        console.error("Failed to fetch user for chat", err);
      }
    };

    fetchUser();
    setIsLoaded(true);
  }, []);

  const toggleSidebar = () => {
    const newState = !sidebarOpen;
    setSidebarOpen(newState);
    localStorage.setItem("sidebar_open", newState.toString());
  };

  const handleLogout = () => {
    localStorage.removeItem("auth_token");
    router.push("/sign-in");
  };

  if (!isLoaded) return null; // Avoid hydration mismatch

  return (
    <TaskProvider>
      <div className="min-h-screen bg-white flex relative">
        {/* Mobile overlay */}
      {mobileMenuOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40 lg:hidden"
          onClick={() => setMobileMenuOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={cn(
          "fixed lg:relative inset-y-0 left-0 z-50 flex flex-col bg-white border-r border-gray-200 transition-all duration-300",
          sidebarOpen ? "w-[280px]" : "w-[72px]",
          mobileMenuOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        )}
      >
        {/* Logo */}
        <div className="h-16 flex items-center px-4 border-b border-gray-100">
          <Link href="/dashboard" className="flex items-center gap-3">
            <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
              <CheckSquare className="w-5 h-5 text-white" />
            </div>
            {sidebarOpen && (
              <span className="font-bold text-xl tracking-tight text-gray-900">ProTodo</span>
            )}
          </Link>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-3 space-y-1">
          {navItems.map((item) => {
            const isActive = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all duration-150",
                  isActive
                    ? "bg-primary-50 text-primary-700 shadow-sm"
                    : "text-gray-600 hover:bg-gray-50 hover:text-gray-900"
                )}
                aria-label={item.label}
              >
                <item.icon className={cn("w-5 h-5 flex-shrink-0", isActive ? "text-primary-600" : "text-gray-400")} />
                {sidebarOpen && (
                  <span className="font-semibold">{item.label}</span>
                )}
              </Link>
            );
          })}
        </nav>

        {/* Bottom Actions */}
        <div className="p-3 border-t border-gray-100 space-y-1">
          <button
            onClick={handleLogout}
            className={cn(
              "w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-red-600 hover:bg-red-50 transition-all duration-150",
              !sidebarOpen && "justify-center px-0"
            )}
            title="Logout"
          >
            <LogOut className="w-5 h-5 flex-shrink-0" />
            {sidebarOpen && <span className="font-medium">Logout</span>}
          </button>

          <button
            onClick={toggleSidebar}
            className="hidden lg:flex w-full items-center justify-center gap-2 px-3 py-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
          >
            {sidebarOpen ? (
              <>
                <ChevronLeft className="w-4 h-4" />
                <span className="text-sm">Collapse</span>
              </>
            ) : (
              <ChevronRight className="w-4 h-4" />
            )}
          </button>
        </div>
      </aside>

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0 bg-gray-50/30">
        {/* Header */}
        <header className="h-16 flex items-center justify-between px-4 md:px-6 border-b border-gray-200 bg-white sticky top-0 z-30">
          <div className="flex items-center gap-4">
            <button
              onClick={() => setMobileMenuOpen(true)}
              className="lg:hidden p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
            >
              <Menu className="w-5 h-5" />
            </button>
            <h1 className="text-lg font-bold text-gray-900 capitalize hidden sm:block">
              {pathname.split("/").pop() || "Dashboard"}
            </h1>
          </div>

          <div className="flex items-center gap-3 md:gap-6">
            {/* Global Search Hint */}
            <div className="hidden lg:flex items-center gap-2 text-gray-400 bg-gray-50 px-3 py-1.5 rounded-md border border-gray-100 italic text-sm">
               <Search className="w-4 h-4" />
               <span>Quick search available in Tasks...</span>
            </div>

            <div className="flex items-center gap-3 px-2 py-1 bg-gray-50 rounded-full border border-gray-100">
               <span className="text-sm font-semibold text-gray-700 hidden md:block pl-2">My workspace</span>
               <div className="w-8 h-8 bg-primary-600 rounded-full flex items-center justify-center text-white shadow-sm font-bold text-xs">
                 JD
               </div>
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 overflow-y-auto w-full">
           <div className="max-w-[1600px] mx-auto">
              {children}
           </div>
        </main>
      </div>

      {/* Chat Bot Integration */}
      {userId && <ChatPanel userId={userId} />}
    </div>
    </TaskProvider>
  );
}
