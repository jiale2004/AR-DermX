const CONSENT_STORAGE_KEY = "ardermx.consent.cameraAndTerms.v1";

/**
 * Client-side FR-02 consent persistence for Terms, Privacy, and scan use.
 */
export class ConsentStore {
  static hasAccepted() {
    try {
      return localStorage.getItem(CONSENT_STORAGE_KEY) === "1";
    } catch {
      return false;
    }
  }

  static accept() {
    try {
      localStorage.setItem(CONSENT_STORAGE_KEY, "1");
    } catch {
      // Ignore quota / private-mode failures; UI still requires explicit accept.
    }
  }
}

export const TERMS_OF_SERVICE = `AR-DermX Terms of Service

AR-DermX is a screening and education tool. It does not provide medical diagnosis, treatment, or emergency care. Outputs from the AI model are probabilistic estimates and may be incorrect.

By using AR-DermX you agree that:
1. You will not rely on screening results as a substitute for professional medical advice.
2. You will seek qualified clinical care for concerning or changing skin lesions.
3. You will use uploaded images only for personal screening.
4. You will not misuse the service to harm others or violate applicable law.

The service may change, and features may be unavailable without notice. Use is at your own risk.`;

export const PRIVACY_POLICY = `AR-DermX Privacy Policy

When you upload a skin photo while signed in, the original image and Grad-CAM overlay may be stored on the server as file paths linked to your account so you can review history and export reports.

We use your account details (username, email, optional profile fields) for authentication and personalisation. Passwords are stored as bcrypt hashes. Session access uses JWT tokens.

AR-DermX is a screening aid, not a clinical diagnosis system.`;
