import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type * as AuthApiModule from "../../../lib/auth-api";
import { authApi } from "../../../lib/auth-api";
import { ResendVerificationPanel } from "./ResendVerificationPanel";

vi.mock("../../../lib/auth-api", async () => {
  const actual = await vi.importActual<typeof AuthApiModule>("../../../lib/auth-api");
  return {
    ...actual,
    authApi: { ...actual.authApi, resendVerificationEmail: vi.fn() },
  };
});

describe("ResendVerificationPanel", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("sends a resend request, displays Gmail/Spam/Junk guidance, and starts 60s cooldown", async () => {
    vi.mocked(authApi.resendVerificationEmail).mockResolvedValue({
      message:
        "If an unverified account exists for this email, a fresh verification link has been sent. Please check your Gmail Inbox, Spam, or Junk folder.",
    });

    const user = userEvent.setup();
    render(<ResendVerificationPanel initialEmail="pending@example.com" />);

    const button = screen.getByRole("button", { name: /resend verification email/i });
    await user.click(button);

    await waitFor(() => {
      expect(authApi.resendVerificationEmail).toHaveBeenCalledWith("pending@example.com");
    });

    expect(await screen.findByRole("status")).toHaveTextContent(/Spam, or Junk/i);
    expect(screen.getByRole("button")).toBeDisabled();
    expect(screen.getByRole("button")).toHaveTextContent(/resend available in 60s/i);
  });

  it("syncs cooldown from server 429 Retry-After response", async () => {
    const { ApiError } = await vi.importActual<typeof AuthApiModule>("../../../lib/auth-api");
    vi.mocked(authApi.resendVerificationEmail).mockRejectedValue(
      new ApiError(
        "RATE_LIMITED",
        "Please wait 42 seconds before requesting another verification email.",
        429,
        "/api/v1/auth/resend-verification",
        undefined,
        42
      )
    );

    const user = userEvent.setup();
    render(<ResendVerificationPanel initialEmail="pending@example.com" />);

    await user.click(screen.getByRole("button", { name: /resend verification email/i }));

    expect(await screen.findByRole("alert")).toHaveTextContent(/wait 42 seconds/i);
    expect(screen.getByRole("button")).toBeDisabled();
    expect(screen.getByRole("button")).toHaveTextContent(/resend available in 42s/i);
  });
});

