# Firebase Cloud Messaging setup (Web)

1. Open Firebase Console and create/select the KisanVision360 Firebase project.
2. Register a **Web app** and copy its web configuration into `.env`:
   - `FIREBASE_API_KEY`
   - `FIREBASE_AUTH_DOMAIN`
   - `FIREBASE_PROJECT_ID`
   - `FIREBASE_STORAGE_BUCKET`
   - `FIREBASE_MESSAGING_SENDER_ID`
   - `FIREBASE_APP_ID`
3. In Project settings > Cloud Messaging, generate/use the Web Push certificate key and set `FIREBASE_VAPID_KEY`.
4. Create a Firebase Admin service-account key. Store the JSON outside the project directory and outside source control. Set `FIREBASE_ADMIN_CREDENTIALS` to its absolute path on the server.
5. Install dependencies with `pip install -r requirements.txt`.
6. Deploy the application over HTTPS. Browser push requires a secure context (localhost is allowed for development).
7. Sign in as a farmer, open Notifications, and press **Enable Phone Notifications**. Allow browser permission.
8. The browser obtains an FCM token and registers it at `/api/push/register`. New notifications are saved in the existing in-app notification system and are also sent to registered FCM devices when the Admin SDK is configured.

## Security

- Never commit the Admin service-account JSON or `.env`.
- Firebase web config and VAPID public key are intended for client use; Admin credentials are private.
- Push tokens are associated with the currently authenticated user.
- Revoke browser permission or clear site data to stop browser notifications; unregister a token via `/api/push/unregister` when implementing a sign-out/device-management UI.

## Troubleshooting

- Check HTTPS, browser notification permission, Firebase project ID, VAPID key and sender ID.
- Confirm the Admin service-account belongs to the same Firebase project.
- Check server logs for Firebase Admin initialization or delivery errors.
- Some browsers do not support FCM equally; test on the target Chrome/Android versions.
