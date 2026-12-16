"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { ApiError } from "@/lib/api";
import AuthShell, { fieldClass, labelClass, primaryButtonClass } from "@/components/AuthShell";
import { Notice, Spinner } from "@/components/ui";

export default function LoginPage() {
  const { login, status } = useAuth();
  const router = useRouter();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    if (status === "authenticated") router.replace("/translate");
  }, [status, router]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await login(email, password);
      router.replace("/translate");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not log in. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <AuthShell>
      <h1 className="text-[32px] font-bold leading-none tracking-[-0.01em]">Log in</h1>
      <p className="mt-2 text-[16px] text-ink-2">Welcome back to Transly.</p>

      <form onSubmit={handleSubmit} className="mt-8 space-y-5">
        <label className="block">
          <span className={labelClass}>Email</span>
          <input
              type="email"
            required
            autoComplete="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className={fieldClass}
            placeholder="you@example.com"
          />
        </label>
        <label className="block">
          <span className={labelClass}>Password</span>
          <input
              type="password"
            required
            autoComplete="current-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className={fieldClass}
            placeholder="Your password"
          />
        </label>

        {error && <Notice>{error}</Notice>}

        <button type="submit" disabled={submitting} className={primaryButtonClass}>
          {submitting && <Spinner />}
          {submitting ? "Logging in…" : "Log in"}
        </button>
      </form>

      <p className="mt-6 text-[15px] text-ink-2">
        Don&apos;t have an account?{" "}
        <Link href="/register" className="font-medium text-ink underline">
          Sign up
        </Link>
      </p>
    </AuthShell>
  );
}
