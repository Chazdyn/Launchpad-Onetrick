 (cd "$(git rev-parse --show-toplevel)" && git apply --3way <<'EOF' 
diff --git a/launch.bat b/launch.bat
index 734b9bdf0bac81d5386c8046c1e18a1017ec3c3e..5d6816d277c49ce7a692078fad57f34b62ac761e 100644
--- a/launch.bat
+++ b/launch.bat
@@ -1,58 +1,59 @@
-@echo off
-setlocal EnableDelayedExpansion
-cd /d "%~dp0"
-
-echo ================================
-echo  Launchpad MK2 Controller
-echo ================================
-echo.
-
-echo [1/4] Checking Node.js...
-node --version >nul 2>&1
-if !errorlevel! neq 0 (
-    echo FAIL: Node.js not found.
-    echo Install from: https://nodejs.org/
-    pause
-    exit /b 1
-)
-for /f "tokens=*" %%v in ('node --version') do echo OK: Node.js %%v
-
-echo [2/4] Checking npm...
-npm --version >nul 2>&1
-if !errorlevel! neq 0 (
-    echo FAIL: npm not found. Reinstall Node.js.
-    pause
-    exit /b 1
-)
-for /f "tokens=*" %%v in ('npm --version') do echo OK: npm %%v
-
-echo [3/4] Checking dependencies...
-if not exist "%~dp0node_modules\electron\dist\electron.exe" (
-    echo Installing - first run only, please wait a few minutes...
-    echo.
-    call npm install --no-audit --no-fund
-    if !errorlevel! neq 0 (
-        echo.
-        echo FAIL: npm install failed. See error above.
-        pause
-        exit /b 1
-    )
-    if not exist "%~dp0node_modules\electron\dist\electron.exe" (
-        echo FAIL: electron.exe still missing after install.
-        pause
-        exit /b 1
-    )
-    echo OK: Installed.
-) else (
-    echo OK: Already installed.
-)
-
-echo [4/4] Starting...
-echo.
-"%~dp0node_modules\electron\dist\electron.exe" "%~dp0"
-if !errorlevel! neq 0 (
-    echo.
-    echo App closed with error code !errorlevel!
-    pause
-)
-endlocal
+@echo off
+setlocal EnableDelayedExpansion
+cd /d "%~dp0"
+
+echo ================================
+echo  Launchpad MK2 Controller
+echo ================================
+echo.
+
+echo [1/4] Checking Node.js...
+node --version >nul 2>&1
+if !errorlevel! neq 0 (
+    echo FAIL: Node.js not found.
+    echo Install from: https://nodejs.org/
+    pause
+    exit /b 1
+)
+for /f "tokens=*" %%v in ('node --version') do echo OK: Node.js %%v
+
+echo [2/4] Checking npm...
+npm --version >nul 2>&1
+if !errorlevel! neq 0 (
+    echo FAIL: npm not found. Reinstall Node.js.
+    pause
+    exit /b 1
+)
+for /f "tokens=*" %%v in ('npm --version') do echo OK: npm %%v
+
+echo [3/4] Checking dependencies...
+if not exist "%~dp0node_modules\electron\dist\electron.exe" (
+    echo Installing dependencies (including dev dependencies needed to run Electron)...
+    echo.
+    call npm install --include=dev --no-audit --no-fund
+    if !errorlevel! neq 0 (
+        echo.
+        echo FAIL: npm install failed. See error above.
+        pause
+        exit /b 1
+    )
+    if not exist "%~dp0node_modules\electron\dist\electron.exe" (
+        echo FAIL: electron.exe still missing after install.
+        echo Try deleting node_modules and running this launcher again.
+        pause
+        exit /b 1
+    )
+    echo OK: Installed.
+) else (
+    echo OK: Already installed.
+)
+
+echo [4/4] Starting...
+echo.
+"%~dp0node_modules\electron\dist\electron.exe" "%~dp0"
+if !errorlevel! neq 0 (
+    echo.
+    echo App closed with error code !errorlevel!
+    pause
+)
+endlocal
 
EOF
)
