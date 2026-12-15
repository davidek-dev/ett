/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the inference API, e.g. https://ett-api-xyz.a.run.app. Empty = same origin. */
  readonly VITE_API_URL?: string;
  /** Optional Stadia Maps key. Prefer domain authentication in the Stadia dashboard. */
  readonly VITE_STADIA_API_KEY?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
