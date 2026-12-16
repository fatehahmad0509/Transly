"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/lib/auth-context";
import { LoadingScreen } from "@/components/ui";

export default function RootPage() {
  const { status } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (status === "authenticated") router.replace("/translate");
    if (status === "unauthenticated") router.replace("/login");
  }, [status, router]);

  return (
    <LoadingScreen />
  );
}
