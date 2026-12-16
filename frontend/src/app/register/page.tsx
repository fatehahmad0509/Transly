"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { ApiError } from "@/lib/api";
import AuthShell, { fieldClass, labelClass, primaryButtonClass } from "@/components/AuthShell";
import { Notice, Spinner } from "@/components/ui";

export default function RegisterPage() {
  const { register, status } = useAuth();
  const router = useRouter();

  const [fullName, setFullName] = useState("");
  const [username, setUsername] = useState("");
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
      await register({ full_name: fullName, username, email, password });
      router.replace("/translate");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not create account. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <AuthShell>
      <h1 className="text-[32px] font-bold leading-none tracking-[-0.01em]">Create an account</h1>
      <p className="mt-2 text-[16px] text-ink-2">Translate the text in any photo.</p>

      <form onSubmit={handleSubmit} className="mt-8 space-y-5">
        <label className="block">
          <span className={labelClass}>Full name</span>
          <input
            required
            autoComplete="name"
            value={fullName}
            onChange={(e) => setFullName(e.target.value)}
            className={fieldClass}
            placeholder="Jane Doe"
          />
        </label>
        <label className="block">
          <span className={labelClass}>Username</span>
          <input
            required
            autoComplete="username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            className={fieldClass}
            placeholder="jane"
          />
        </label>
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
            minLength={8}
            autoComplete="new-password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            className={fieldClass}
            placeholder="At least 8 characters"
          />
        </label>

        {error && <Notice>{error}</Notice>}

        <button type="submit" disabled={submitting} className={primaryButtonClass}>
          {submitting && <Spinner />}
          {submitting ? "Creating account…" : "Sign up"}
        </button>
      </form>

      <p className="mt-6 text-[15px] text-ink-2">
        Already have an account?{" "}
        <Link href="/login" className="font-medium text-ink underline">
          Log in
        </Link>
      </p>
    </AuthShell>
  );
}
