import { describe, expect, it } from "vitest";

import {
  APP_BRAND_TERMINAL_LABEL,
  APP_RELEASE_TAG,
  APP_TERMINAL_LABEL,
  APP_VERSION,
  APP_VERSION_TAG,
} from "./app-version";

describe("app-version centralized configuration", () => {
  it("exposes synchronized v2.7.0 release identifiers", () => {
    expect(APP_VERSION).toBe("2.7.0");
    expect(APP_VERSION_TAG).toBe("v2.7.0");
    expect(APP_RELEASE_TAG).toBe("v2.7.0-scientific-verified");
    expect(APP_TERMINAL_LABEL).toBe("TERMINAL V2.7.0");
    expect(APP_BRAND_TERMINAL_LABEL).toBe("INVEST IQ TERMINAL V2.7.0");
  });
});

