"use client";

import * as React from "react";
import { User, Bell, Shield, Palette, Save, Lock } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { authApi, ApiError } from "@/lib/api";
import { ToastContainer, useToast } from "@/components/ui/Toast";
import { cn } from "@/lib/utils";

export default function SettingsPage() {
  const [user, setUser] = React.useState<any>(null);
  const [loading, setLoading] = React.useState(true);
  const [saving, setSaving] = React.useState(false);
  const { toasts, toast, removeToast } = useToast();

  const [name, setName] = React.useState("");
  const [email, setEmail] = React.useState("");
  
  const [currentPassword, setCurrentPassword] = React.useState("");
  const [newPassword, setNewPassword] = React.useState("");
  const [confirmPassword, setConfirmPassword] = React.useState("");

  React.useEffect(() => {
    fetchProfile();
  }, [toast]);

  const fetchProfile = async () => {
    try {
      const data = await authApi.getUser();
      setUser(data);
      setName(data.name || "");
      setEmail(data.email || "");
    } catch (err) {
      toast.error("Error", "Failed to load profile");
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      await authApi.updateProfile({ name, email });
      toast.success("Success", "Profile updated successfully");
    } catch (err) {
      const msg = err instanceof ApiError ? err.detail : "Failed to update profile";
      toast.error("Error", msg);
    } finally {
      setSaving(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    if (newPassword !== confirmPassword) {
      toast.error("Error", "Passwords do not match");
      return;
    }
    setSaving(true);
    try {
      await authApi.updateProfile({ 
        current_password: currentPassword, 
        new_password: newPassword 
      });
      toast.success("Success", "Password changed successfully");
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
    } catch (err) {
      const msg = err instanceof ApiError ? err.detail : "Failed to change password";
      toast.error("Error", msg);
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <div className="p-8"><div className="animate-pulse h-10 w-48 bg-gray-200 rounded mb-8" /><div className="h-64 bg-gray-100 rounded" /></div>;

  return (
    <div className="space-y-6">
      <ToastContainer toasts={toasts} onClose={removeToast} />
      <div>
        <h1 className="text-3xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-600">Manage your account preferences and security.</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-1 space-y-1">
          <SettingsNav icon={User} label="General & Profile" active />
          <SettingsNav icon={Lock} label="Security" />
          <SettingsNav icon={Bell} label="Notifications" />
          <SettingsNav icon={Palette} label="Appearance" />
        </div>

        <div className="lg:col-span-2 space-y-8">
          <Card className="p-6">
            <div className="flex items-center gap-3 mb-6">
              <div className="w-10 h-10 bg-blue-50 rounded-lg flex items-center justify-center text-blue-600">
                <User className="w-6 h-6" />
              </div>
              <h3 className="text-lg font-bold">Profile Details</h3>
            </div>
            <form onSubmit={handleUpdateProfile} className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Input label="Full Name" value={name} onChange={(e) => setName(e.target.value)} />
                <Input label="Email Address" value={email} onChange={(e) => setEmail(e.target.value)} type="email" />
              </div>
              <div className="flex justify-end">
                <Button type="submit" isLoading={saving} leftIcon={<Save className="w-4 h-4" />}>
                  Save Changes
                </Button>
              </div>
            </form>
          </Card>

          <Card className="p-6">
             <div className="flex items-center gap-3 mb-6">
              <div className="w-10 h-10 bg-amber-50 rounded-lg flex items-center justify-center text-amber-600">
                <Shield className="w-6 h-6" />
              </div>
              <h3 className="text-lg font-bold">Update Password</h3>
            </div>
            <form onSubmit={handleChangePassword} className="space-y-4">
              <Input label="Current Password" type="password" value={currentPassword} onChange={(e) => setCurrentPassword(e.target.value)} required />
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <Input label="New Password" type="password" value={newPassword} onChange={(e) => setNewPassword(e.target.value)} required />
                <Input label="Confirm Password" type="password" value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} required />
              </div>
              <div className="flex justify-end">
                <Button type="submit" variant="secondary" isLoading={saving}>
                  Update Password
                </Button>
              </div>
            </form>
          </Card>
        </div>
      </div>
    </div>
  );
}

function SettingsNav({ icon: Icon, label, active = false }: any) {
  return (
    <button className={cn(
      "w-full flex items-center gap-3 px-4 py-3 rounded-lg text-sm font-medium transition-colors",
      active ? "bg-white text-blue-700 shadow-sm border border-gray-100" : "text-gray-600 hover:bg-gray-100"
    )}>
      <Icon className="w-4 h-4" />
      {label}
    </button>
  );
}
