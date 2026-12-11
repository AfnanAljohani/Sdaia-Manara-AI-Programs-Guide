# رفع منارة على App Store

> كل شي في هذا المجلد جاهز: مشروع التطبيق، والأيقونة، وصور المتجر، ونصوص الصفحة، وسياسة الخصوصية، وزر بناء ورفع من GitHub بدون ما تحتاجين Mac. الخطوات اللي تحت لازم تسوينها أنتِ لأنها باسمك وحسابك.

## 1. حساب Apple Developer (مرة وحدة)
1. ادخلي https://developer.apple.com/programs/enroll/ بحساب Apple فيه التحقق بخطوتين.
2. سجّلي **كفرد (Individual)**. اسمك القانوني يطلع كبائع في المتجر. الاشتراك 99 دولار في السنة (يطلع بعملتك وقت الدفع).
3. انتظري رسالة القبول من أبل.

## 2. سجّلي التطبيق
1. في https://developer.apple.com/account/resources/identifiers/list اضغطي **+** ← App IDs ← App، واكتبي:
   - Description: `Manara`
   - Bundle ID (Explicit): `com.afnanaljohani.manara`
   - ما تحتاجين تفعّلين أي Capability.
2. في https://appstoreconnect.apple.com ← Apps ← **+ New App**:
   - Platform: iOS · Name: `منارة: دليل الذكاء الاصطناعي` · Primary language: Arabic
   - Bundle ID: اختاري `com.afnanaljohani.manara` · SKU: `manara-ios` · User access: Full access

## 3. مفتاح الرفع من GitHub
1. App Store Connect ← **Users and Access** ← **Integrations** ← **App Store Connect API** ← Team Keys ← **+**.
2. الاسم `GitHub Manara` والصلاحية **Admin** (لازم عشان التوقيع التلقائي).
3. نزّلي ملف `.p8` (ينزل مرة وحدة بس)، وانسخي **Key ID** و **Issuer ID** من نفس الصفحة.
4. **Team ID** تلقينه في https://developer.apple.com/account ← Membership details.
5. في مستودع منارة على GitHub ← **Settings** ← **Secrets and variables** ← **Actions** ← **New repository secret**، أضيفي أربعة:

| الاسم | القيمة |
|---|---|
| `APPLE_TEAM_ID` | Team ID |
| `ASC_KEY_ID` | Key ID |
| `ASC_ISSUER_ID` | Issuer ID |
| `ASC_KEY_P8` | محتوى ملف .p8 كامل (افتحيه بمحرر نصوص وانسخي كل الأسطر) |

المفتاح يبقى سري في GitHub، وما يطلع في الكود ولا في السجلات.

## 4. ابني وارفعي (كل إصدار)
1. GitHub ← **Actions** ← **iOS app · build and upload to TestFlight** ← **Run workflow** ← اكتبي الإصدار `1.0` ← Run.
2. ياخذ تقريبًا 10 إلى 20 دقيقة. إذا طلع خطأ، صوّريه لي.
3. بعد ما يخلص، تنتظرين شوي لين أبل تعالج النسخة، وتطلع في App Store Connect ← التطبيق ← **TestFlight**.
4. نزّلي تطبيق **TestFlight** على جوالك وجرّبي منارة قبل النشر.

## 5. صفحة المتجر والإرسال للمراجعة
1. في App Store Connect ← التطبيق ← صفحة الإصدار 1.0، انسخي النصوص من `store/listing.md`:
   - الاسم والعنوان الفرعي والوصف والكلمات المفتاحية والنص الترويجي.
   - روابط الدعم والتسويق وسياسة الخصوصية.
2. ارفعي الصور من `store/screenshots` (مقاس iPhone 6.9 إنش).
3. **App Privacy** ← Data Not Collected.
4. **Age Rating** ← جاوبي على الأسئلة كلها بـ None (ينتج 4+). **Pricing** ← Free.
5. اختاري النسخة اللي رفعتيها (Build)، والصقي «Notes for App Review» من `store/listing.md`.
6. **Add for Review** ← **Submit**.

## إذا رفضت أبل
أكثر سبب يرفضون فيه تطبيقات الويب هو البند 4.2 (Minimum Functionality). منارة فيها أشياء ما يقدمها الموقع: تشتغل بدون إنترنت، ومشاركة من قائمة الجوال، وتذكيرات لمراجعة التسجيل، واهتزاز خفيف عند الحفظ. إذا رفضوا، أرسلي لي نص الرفض وأضيف اللي يطلبونه.

## للمطوّرين
```bash
cd app
npm ci
npm run web            # يجهّز www من frontend/ مع الخطوط وملف native.js
npx cap sync ios       # يحتاج Node 24
npx cap open ios       # على Mac فيه Xcode، إذا تبين تجربينه على المحاكي
```
- معرّف التطبيق `com.afnanaljohani.manara`، وللآيفون فقط، وأقل إصدار iOS 16.
- أي تعديل على الموقع يدخل التطبيق في الإصدار الجاي: شغّلي الـ workflow مرة ثانية بإصدار أعلى (مثل 1.1).
