; Enable Unicode installer for full Vietnamese & English text support
Unicode True

; Set search path
!addincludedir "${__FILEDIR__}"

; Installer initial constants
!define PRODUCT_NAME "Ultra Remote"
!define PRODUCT_VERSION "${VERSION}"
!define PRODUCT_VERSION_NUMERIC "${VERSION_NUMERIC}"
!define PRODUCT_PUBLISHER "Ultra Remote"
!define PRODUCT_WEB_SITE "https://ultraremote.app/"
!define APP_NAME "Ultra Remote"
!define UNINSTALL_REG_KEY "Ultra Remote"
!define PRODUCT_SERVICE_NAME "CrossDeskService"

; Installer icon path
!define MUI_ICON "${__FILEDIR__}\..\..\resources\windows\crossdesk.ico"

; Compression settings
SetCompressor /FINAL lzma

; Request admin privileges (needed to write HKLM)
RequestExecutionLevel admin

; ------ MUI2 Modern UI Definition ------
!include "MUI2.nsh"
!define MUI_ABORTWARNING
!define MUI_LANGDLL_REGISTRY_ROOT "HKCU"
!define MUI_LANGDLL_REGISTRY_KEY "Software\${PRODUCT_NAME}"
!define MUI_LANGDLL_REGISTRY_VALUENAME "Installer Language"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES

; Add run-after-install option
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_TEXT "$(STR_RUN_APP)"
!define MUI_FINISHPAGE_RUN_FUNCTION LaunchApp

!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES

!insertmacro MUI_LANGUAGE "Vietnamese"
!insertmacro MUI_LANGUAGE "English"
!insertmacro MUI_RESERVEFILE_LANGDLL
; ------ End of MUI2 Definition ------

; Bilingual Vietnamese / English installer strings
LangString STR_RUN_APP ${LANG_VIETNAMESE} "Mở ${PRODUCT_NAME}"
LangString STR_RUN_APP ${LANG_ENGLISH} "Run ${PRODUCT_NAME}"

LangString STR_RUNNING_INSTALL ${LANG_VIETNAMESE} "${PRODUCT_NAME} đang chạy. Bạn có muốn đóng ứng dụng để tiếp tục cài đặt không?"
LangString STR_RUNNING_INSTALL ${LANG_ENGLISH} "${PRODUCT_NAME} is running. Do you want to close it and continue the installation?"

LangString STR_INSTALL_ABORTED ${LANG_VIETNAMESE} "Quá trình cài đặt đã bị hủy."
LangString STR_INSTALL_ABORTED ${LANG_ENGLISH} "Installation has been aborted."

LangString STR_AUTOSTART_RETRY_DETAIL ${LANG_VIETNAMESE} "${PRODUCT_NAME} sẽ thử lại di chuyển cấu hình tự khởi động ở lần mở tiếp theo."
LangString STR_AUTOSTART_RETRY_DETAIL ${LANG_ENGLISH} "${PRODUCT_NAME} will retry auto-start migration on the next launch."

LangString STR_AUTOSTART_RETRY_MSG ${LANG_VIETNAMESE} "${PRODUCT_NAME} sẽ thử lại di chuyển cấu hình tự khởi động khi bạn mở ứng dụng lần tới."
LangString STR_AUTOSTART_RETRY_MSG ${LANG_ENGLISH} "${PRODUCT_NAME} will retry auto-start migration when you next open it."

LangString STR_RUNNING_UNINSTALL ${LANG_VIETNAMESE} "${PRODUCT_NAME} đang chạy. Bạn có muốn đóng ứng dụng và gỡ cài đặt không?"
LangString STR_RUNNING_UNINSTALL ${LANG_ENGLISH} "${PRODUCT_NAME} is running. Do you want to close it and uninstall?"

LangString STR_UNINSTALL_ABORTED ${LANG_VIETNAMESE} "Quá trình gỡ cài đặt đã bị hủy."
LangString STR_UNINSTALL_ABORTED ${LANG_ENGLISH} "Uninstallation has been aborted."

LangString STR_AUTOSTART_REMOVE_FAIL ${LANG_VIETNAMESE} "Không thể xóa mục tự khởi động của ${PRODUCT_NAME}. Vui lòng xóa các tác vụ CrossDesk Autostart còn lại trong Task Scheduler."
LangString STR_AUTOSTART_REMOVE_FAIL ${LANG_ENGLISH} "Could not remove ${PRODUCT_NAME} auto-start. Remove any remaining CrossDesk Autostart tasks in Task Scheduler."

LangString STR_PURGE_PROFILE_PROMPT ${LANG_VIETNAMESE} "Xóa ID thiết bị của máy, mật khẩu đã lưu và danh sách thiết bị tin cậy? Chọn Không (No) để giữ lại khi cài đặt lại."
LangString STR_PURGE_PROFILE_PROMPT ${LANG_ENGLISH} "Delete the machine device ID, saved password and trusted devices? Choose No to keep them for reinstallation."

LangString STR_PURGE_PROFILE_FAIL ${LANG_VIETNAMESE} "Không thể xóa hồ sơ thiết bị. Hãy đóng tất cả tiến trình ${PRODUCT_NAME} và thử gỡ cài đặt lại."
LangString STR_PURGE_PROFILE_FAIL ${LANG_ENGLISH} "Could not delete the machine profile. Close all ${PRODUCT_NAME} processes and retry the uninstall."

LangString STR_STOP_SERVICE_DETAIL ${LANG_VIETNAMESE} "Đang dừng dịch vụ ${PRODUCT_NAME} hiện có..."
LangString STR_STOP_SERVICE_DETAIL ${LANG_ENGLISH} "Stopping existing ${PRODUCT_NAME} service..."

LangString STR_STOP_SERVICE_SCM_DETAIL ${LANG_VIETNAMESE} "Đang dừng dịch vụ ${PRODUCT_NAME} qua Service Control Manager..."
LangString STR_STOP_SERVICE_SCM_DETAIL ${LANG_ENGLISH} "Stopping existing ${PRODUCT_NAME} service via Service Control Manager..."

LangString STR_STOP_SERVICE_FAIL ${LANG_VIETNAMESE} "Không thể dừng dịch vụ ${PRODUCT_NAME} hiện có. Quá trình cài đặt sẽ dừng lại."
LangString STR_STOP_SERVICE_FAIL ${LANG_ENGLISH} "Failed to stop the existing ${PRODUCT_NAME} service. The installation will be aborted."

LangString STR_REG_SERVICE_DETAIL ${LANG_VIETNAMESE} "Đang đăng ký dịch vụ ${PRODUCT_NAME}..."
LangString STR_REG_SERVICE_DETAIL ${LANG_ENGLISH} "Registering ${PRODUCT_NAME} service..."

LangString STR_REG_SERVICE_FAIL ${LANG_VIETNAMESE} "Không thể đăng ký dịch vụ ${PRODUCT_NAME}. Quá trình cài đặt sẽ dừng lại."
LangString STR_REG_SERVICE_FAIL ${LANG_ENGLISH} "Failed to register the ${PRODUCT_NAME} service. The installation will be aborted."

LangString STR_UNATTENDED_RESTART_FAIL ${LANG_VIETNAMESE} "Không thể khởi động lại dịch vụ chạy nền. Hãy chạy CrossDesk.exe --service-start với quyền quản trị (Administrator)."
LangString STR_UNATTENDED_RESTART_FAIL ${LANG_ENGLISH} "Could not restart the unattended host. Run CrossDesk.exe --service-start from an administrator terminal."

LangString STR_REG_SERVICE_OK ${LANG_VIETNAMESE} "Đã đăng ký dịch vụ ${PRODUCT_NAME}"
LangString STR_REG_SERVICE_OK ${LANG_ENGLISH} "${PRODUCT_NAME} service registered"

LangString STR_MISSING_SERVICE_BIN ${LANG_VIETNAMESE} "Thiếu tệp dịch vụ ${PRODUCT_NAME} trong gói cài đặt. Quá trình cài đặt sẽ dừng lại."
LangString STR_MISSING_SERVICE_BIN ${LANG_ENGLISH} "${PRODUCT_NAME} service files are missing from the installer package. The installation will be aborted."

LangString STR_UN_STOP_SERVICE_DETAIL ${LANG_VIETNAMESE} "Đang dừng dịch vụ ${PRODUCT_NAME}..."
LangString STR_UN_STOP_SERVICE_DETAIL ${LANG_ENGLISH} "Stopping ${PRODUCT_NAME} service..."

LangString STR_UN_REMOVE_SERVICE_DETAIL ${LANG_VIETNAMESE} "Đang gỡ bỏ dịch vụ ${PRODUCT_NAME}..."
LangString STR_UN_REMOVE_SERVICE_DETAIL ${LANG_ENGLISH} "Removing ${PRODUCT_NAME} service..."

LangString STR_UN_REMOVE_SERVICE_SCM ${LANG_VIETNAMESE} "Đang gỡ bỏ dịch vụ ${PRODUCT_NAME} qua Service Control Manager..."
LangString STR_UN_REMOVE_SERVICE_SCM ${LANG_ENGLISH} "Removing ${PRODUCT_NAME} service via Service Control Manager..."

LangString STR_UN_STOP_SERVICE_FAIL ${LANG_VIETNAMESE} "Không thể dừng dịch vụ ${PRODUCT_NAME}. Quá trình gỡ cài đặt sẽ dừng lại."
LangString STR_UN_STOP_SERVICE_FAIL ${LANG_ENGLISH} "Failed to stop the ${PRODUCT_NAME} service. Uninstall will be aborted."

LangString STR_UN_REMOVE_SERVICE_FAIL ${LANG_VIETNAMESE} "Không thể gỡ bỏ dịch vụ ${PRODUCT_NAME}. Quá trình gỡ cài đặt sẽ dừng lại."
LangString STR_UN_REMOVE_SERVICE_FAIL ${LANG_ENGLISH} "Failed to remove the ${PRODUCT_NAME} service. Uninstall will be aborted."

LangString STR_UN_REMOVE_USBMMIDD ${LANG_VIETNAMESE} "Đang gỡ bỏ trình điều khiển màn hình ảo usbmmidd do ${PRODUCT_NAME} cài đặt..."
LangString STR_UN_REMOVE_USBMMIDD ${LANG_ENGLISH} "Removing the usbmmidd virtual display driver installed by ${PRODUCT_NAME}..."

; Include LogicLib for process handling
!include "LogicLib.nsh"
!include "FileFunc.nsh"
Var UpdateMode

Function .onInit
    ${GetParameters} $0
    ClearErrors
    ${GetOptions} $0 "/CROSSDESK_UPDATE" $1
    StrCpy $UpdateMode 0
    ${IfNot} ${Errors}
        StrCpy $UpdateMode 1
    ${EndIf}
    ${If} $UpdateMode = 0
        !insertmacro MUI_LANGDLL_DISPLAY
    ${EndIf}
FunctionEnd

Function un.onInit
    !insertmacro MUI_UNGETLANGUAGE
FunctionEnd

Name "${PRODUCT_NAME} ${PRODUCT_VERSION}"
OutFile "ultra-remote-win-x64-${PRODUCT_VERSION}.exe"
VIProductVersion "${PRODUCT_VERSION_NUMERIC}"
VIAddVersionKey /LANG=${LANG_ENGLISH} "CompanyName" "Ultra Remote"
VIAddVersionKey /LANG=${LANG_ENGLISH} "FileDescription" "Ultra Remote Installer"
VIAddVersionKey /LANG=${LANG_ENGLISH} "FileVersion" "${PRODUCT_VERSION}"
VIAddVersionKey /LANG=${LANG_ENGLISH} "LegalCopyright" "Copyright (C) Ultra Remote (based on CrossDesk, GPL-3.0)"
VIAddVersionKey /LANG=${LANG_ENGLISH} "OriginalFilename" "ultra-remote-win-x64-${PRODUCT_VERSION}.exe"
VIAddVersionKey /LANG=${LANG_ENGLISH} "ProductName" "${PRODUCT_NAME}"
VIAddVersionKey /LANG=${LANG_ENGLISH} "ProductVersion" "${PRODUCT_VERSION}"
InstallDir "$PROGRAMFILES\Ultra Remote"
InstallDirRegKey HKCU "Software\${PRODUCT_NAME}" "InstallDir"
ShowInstDetails show

Section "MainSection"
    ; The updater has already coordinated shutdown. Never kill unrelated
    ; instances by name during an unattended upgrade.
    ${If} $UpdateMode = 1
        Goto installApp
    ${EndIf}
    ; Check if CrossDesk is running
    StrCpy $1 "CrossDesk.exe"
    
    nsProcess::_FindProcess "$1"
    Pop $R0
    ${If} $R0 = 0  ;
        MessageBox MB_ICONQUESTION|MB_YESNO "$(STR_RUNNING_INSTALL)" IDYES closeApp IDNO cancelInstall
    ${Else}
        Goto installApp
    ${EndIf}

closeApp:
    nsProcess::_KillProcess "$1"
    Pop $R0
    Sleep 500
    Goto installApp

cancelInstall:
    SetDetailsPrint both
    MessageBox MB_ICONEXCLAMATION|MB_OK "$(STR_INSTALL_ABORTED)"
    Abort

installApp:
    Call StopInstalledService

    SetOutPath "$INSTDIR"
    ; The signed release determines file versions, not filesystem timestamps.
    SetOverwrite on

    ; Main application executable path
    File /oname=CrossDesk.exe "..\..\..\..\build\windows\x64\release\crossdesk.exe"
    File "..\..\..\..\build\windows\x64\release\crossdesk_updater.exe"
    ; Bundle service-side binaries required by the Windows service flow
    File "..\..\..\..\build\windows\x64\release\crossdesk_service.exe"
    File "..\..\..\..\build\windows\x64\release\crossdesk_session_helper.exe"
    File "..\..\..\..\build\windows\x64\release\crossdesk_privacy_cursor_helper.exe"
    File "..\..\..\..\build\windows\x64\release\crossdesk_privacy_window.dll"
    ; Require the Slint runtime so an incomplete build cannot be packaged.
    File "..\..\..\..\build\windows\x64\release\slint_cpp.dll"
    ; Bundle the remaining runtime DLLs from the release output directory
    File /x crossdesk_privacy_window.dll /x slint_cpp.dll "..\..\..\..\build\windows\x64\release\*.dll"
    ; Amyuni usbmmidd_v2 virtual display driver for headless hosts. xmake
    ; copies apps\desktop\resources\windows\usbmmidd_v2 into the release
    ; output directory after building crossdesk; its License.txt ships with it.
    File /r "..\..\..\..\build\windows\x64\release\usbmmidd_v2"

    Call RegisterInstalledService

    ; Import the previous user's startup preference after installing service
    ; binaries. The migration CLI also runs during a silent updater install.
    ClearErrors
    ExecWait '"$INSTDIR\CrossDesk.exe" --autostart-migrate' $0
    ${If} ${Errors}
    ${OrIf} $0 != 0
        DetailPrint "$(STR_AUTOSTART_RETRY_DETAIL)"
        IfSilent +2
        MessageBox MB_ICONEXCLAMATION|MB_OK "$(STR_AUTOSTART_RETRY_MSG)"
    ${EndIf}

    ; Write uninstall information
    WriteUninstaller "$INSTDIR\uninstall.exe"

    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${UNINSTALL_REG_KEY}" "DisplayName" "${PRODUCT_NAME}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${UNINSTALL_REG_KEY}" "UninstallString" "$INSTDIR\uninstall.exe"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${UNINSTALL_REG_KEY}" "DisplayVersion" "${PRODUCT_VERSION}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${UNINSTALL_REG_KEY}" "InstallLocation" "$INSTDIR"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${UNINSTALL_REG_KEY}" "Publisher" "${PRODUCT_PUBLISHER}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${UNINSTALL_REG_KEY}" "URLInfoAbout" "${PRODUCT_WEB_SITE}"
    WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${UNINSTALL_REG_KEY}" "DisplayIcon" "$INSTDIR\CrossDesk.exe"
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${UNINSTALL_REG_KEY}" "NoModify" 1
    WriteRegDWORD HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${UNINSTALL_REG_KEY}" "NoRepair" 1
    WriteRegStr HKCU "Software\${PRODUCT_NAME}" "InstallDir" "$INSTDIR"
SectionEnd

Section -AdditionalIcons
    ; Desktop shortcut
    CreateShortCut "$DESKTOP\${PRODUCT_NAME}.lnk" "$INSTDIR\CrossDesk.exe" "" "$INSTDIR\CrossDesk.exe"

    ; Start menu shortcut
    CreateShortCut "$SMPROGRAMS\${PRODUCT_NAME}.lnk" "$INSTDIR\CrossDesk.exe" "" "$INSTDIR\CrossDesk.exe"
SectionEnd

Section "Uninstall"
    ; Check if CrossDesk is running
    StrCpy $1 "CrossDesk.exe"
    
    nsProcess::_FindProcess "$1"
    Pop $R0
    ${If} $R0 = 0
        MessageBox MB_ICONQUESTION|MB_YESNO "$(STR_RUNNING_UNINSTALL)" IDYES closeApp IDNO cancelUninstall
    ${Else}
        Goto uninstallApp
    ${EndIf}

closeApp:
    nsProcess::_KillProcess "$1"
    Pop $R0
    Sleep 500
    Goto uninstallApp

cancelUninstall:
    SetDetailsPrint both
    MessageBox MB_ICONEXCLAMATION|MB_OK "$(STR_UNINSTALL_ABORTED)"
    Abort

uninstallApp:
    ClearErrors
    ExecWait '"$INSTDIR\CrossDesk.exe" --autostart-uninstall' $0
    ${If} ${Errors}
    ${OrIf} $0 != 0
        MessageBox MB_ICONEXCLAMATION|MB_OK "$(STR_AUTOSTART_REMOVE_FAIL)"
    ${EndIf}
    Call un.UnregisterInstalledService
    SetShellVarContext all
    IfFileExists "$APPDATA\CrossDeskUnattended" 0 keepMachineProfile
    MessageBox MB_YESNO|MB_ICONQUESTION|MB_DEFBUTTON2 "$(STR_PURGE_PROFILE_PROMPT)" /SD IDNO IDNO keepMachineProfile
    ClearErrors
    ExecWait '"$INSTDIR\CrossDesk.exe" --purge-unattended-profile' $0
    ${If} ${Errors}
    ${OrIf} $0 != 0
        MessageBox MB_ICONSTOP|MB_OK "$(STR_PURGE_PROFILE_FAIL)"
        Abort
    ${EndIf}
keepMachineProfile:
    SetShellVarContext current
    Call un.RemoveUsbmmiddDriver

    ; Delete main executable and uninstaller
    Delete "$INSTDIR\CrossDesk.exe"
    Delete "$INSTDIR\crossdesk_updater.exe"
    Delete "$INSTDIR\crossdesk_service.exe"
    Delete "$INSTDIR\crossdesk_session_helper.exe"
    Delete "$INSTDIR\crossdesk_privacy_cursor_helper.exe"
    Delete "$INSTDIR\crossdesk_privacy_window.dll"
    Delete "$INSTDIR\uninstall.exe"

    ; Leave the install directory before removing it
    SetOutPath "$TEMP"

    ; Recursively delete installation directory
    RMDir /r "$INSTDIR"

    ; Delete desktop and start menu shortcuts
    Delete "$DESKTOP\${PRODUCT_NAME}.lnk"
    Delete "$SMPROGRAMS\${PRODUCT_NAME}.lnk"

    ; Delete registry uninstall entry
    DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${UNINSTALL_REG_KEY}"

    ; Delete remembered install dir
    DeleteRegKey HKCU "Software\${PRODUCT_NAME}"

    ; Recursively delete CrossDesk folder in user AppData
    RMDir /r "$APPDATA\CrossDesk"
    RMDir /r "$LOCALAPPDATA\CrossDesk"
SectionEnd

; ------ Functions ------
Function LaunchApp
    ${If} $UpdateMode = 1
        Return
    ${EndIf}
    Exec "$INSTDIR\CrossDesk.exe"
FunctionEnd

Function .onInstFailed
    SetErrorLevel 1
FunctionEnd

Function StopInstalledService
    IfFileExists "$INSTDIR\CrossDesk.exe" 0 stop_with_sc
    IfFileExists "$INSTDIR\crossdesk_service.exe" 0 stop_with_sc

    DetailPrint "$(STR_STOP_SERVICE_DETAIL)"
    ExecWait '"$INSTDIR\CrossDesk.exe" --service-stop' $0
    ${If} $0 = 0
        Return
    ${EndIf}

stop_with_sc:
    DetailPrint "$(STR_STOP_SERVICE_SCM_DETAIL)"
    ExecWait '"$SYSDIR\sc.exe" stop ${PRODUCT_SERVICE_NAME}' $0
    ${If} $0 != 0
    ${AndIf} $0 != 1060
    ${AndIf} $0 != 1062
        MessageBox MB_ICONSTOP|MB_OK "$(STR_STOP_SERVICE_FAIL)"
        Abort
    ${EndIf}
    Sleep 1500
FunctionEnd

Function RegisterInstalledService
    IfFileExists "$INSTDIR\CrossDesk.exe" 0 missing_service_binary
    IfFileExists "$INSTDIR\crossdesk_service.exe" 0 missing_service_binary
    IfFileExists "$INSTDIR\crossdesk_session_helper.exe" 0 missing_service_binary

    DetailPrint "$(STR_REG_SERVICE_DETAIL)"
    ExecWait '"$INSTDIR\CrossDesk.exe" --service-install' $0
    ${If} $0 != 0
        MessageBox MB_ICONSTOP|MB_OK "$(STR_REG_SERVICE_FAIL)"
        Abort
    ${EndIf}

    ; Preserve an existing unattended opt-in and resume it after upgrades.
    ; A fresh install still registers the ordinary on-demand lock-screen service.
    SetRegView 64
    ReadRegDWORD $1 HKLM "Software\CrossDesk\Unattended" "Enabled"
    SetRegView 32
    ${If} $1 = 1
        ExecWait '"$INSTDIR\CrossDesk.exe" --service-start' $0
        ${If} $0 != 0
            MessageBox MB_ICONEXCLAMATION|MB_OK "$(STR_UNATTENDED_RESTART_FAIL)"
        ${EndIf}
    ${EndIf}
    DetailPrint "$(STR_REG_SERVICE_OK)"

    Return

missing_service_binary:
    MessageBox MB_ICONSTOP|MB_OK "$(STR_MISSING_SERVICE_BIN)"
    Abort
FunctionEnd

Function un.UnregisterInstalledService
    ; Also disarm unattended startup when removal must fall back to sc.exe.
    SetRegView 64
    DeleteRegKey HKLM "Software\CrossDesk\Unattended"
    SetRegView 32
    IfFileExists "$INSTDIR\CrossDesk.exe" 0 unregister_with_sc

    DetailPrint "$(STR_UN_STOP_SERVICE_DETAIL)"
    ExecWait '"$INSTDIR\CrossDesk.exe" --service-stop' $0
    ${If} $0 = 0
        DetailPrint "$(STR_UN_REMOVE_SERVICE_DETAIL)"
        ExecWait '"$INSTDIR\CrossDesk.exe" --service-uninstall' $0
        ${If} $0 = 0
            Return
        ${EndIf}
    ${EndIf}

unregister_with_sc:
    DetailPrint "$(STR_UN_REMOVE_SERVICE_SCM)"
    ExecWait '"$SYSDIR\sc.exe" stop ${PRODUCT_SERVICE_NAME}' $0
    ${If} $0 != 0
    ${AndIf} $0 != 1060
    ${AndIf} $0 != 1062
        MessageBox MB_ICONSTOP|MB_OK "$(STR_UN_STOP_SERVICE_FAIL)"
        Abort
    ${EndIf}
    Sleep 1500

    ExecWait '"$SYSDIR\sc.exe" delete ${PRODUCT_SERVICE_NAME}' $0
    ${If} $0 != 0
    ${AndIf} $0 != 1060
        MessageBox MB_ICONSTOP|MB_OK "$(STR_UN_REMOVE_SERVICE_FAIL)"
        Abort
    ${EndIf}
FunctionEnd

; The session helper (or an elevated CrossDesk) installs the bundled usbmmidd
; driver on first headless use and records HKLM\SOFTWARE\CrossDesk\
; UsbmmiddDriverInstalled in the 64-bit registry view. Only a driver CrossDesk
; installed is removed here; one set up by the user for other software stays.
; deviceinstaller64.exe resolves usbmmIdd.dll relative to the working
; directory, so run it from the driver folder. Failures are logged, not fatal:
; the driver can still be removed from Device Manager.
Function un.RemoveUsbmmiddDriver
    IfFileExists "$INSTDIR\usbmmidd_v2\deviceinstaller64.exe" 0 done

    SetRegView 64
    ClearErrors
    ReadRegDWORD $0 HKLM "Software\${PRODUCT_NAME}" "UsbmmiddDriverInstalled"
    ${If} ${Errors}
    ${OrIf} $0 != 1
        SetRegView lastused
        Return
    ${EndIf}

    DetailPrint "$(STR_UN_REMOVE_USBMMIDD)"
    SetOutPath "$INSTDIR\usbmmidd_v2"
    ; Unplug every virtual monitor first (the driver allows up to four).
    StrCpy $1 0
unplug_loop:
    nsExec::ExecToLog '"$INSTDIR\usbmmidd_v2\deviceinstaller64.exe" enableidd 0'
    Pop $2
    IntOp $1 $1 + 1
    ${If} $2 = 0
    ${AndIf} $1 < 4
        Goto unplug_loop
    ${EndIf}
    nsExec::ExecToLog '"$INSTDIR\usbmmidd_v2\deviceinstaller64.exe" stop usbmmidd'
    Pop $2
    nsExec::ExecToLog '"$INSTDIR\usbmmidd_v2\deviceinstaller64.exe" remove usbmmidd'
    Pop $2
    ${If} $2 != 0
        DetailPrint "usbmmidd driver removal returned $2; remove 'USB Mobile Monitor Virtual Display' from Device Manager if it remains"
    ${EndIf}
    SetOutPath "$TEMP"

    DeleteRegValue HKLM "Software\${PRODUCT_NAME}" "UsbmmiddDriverInstalled"
    DeleteRegKey /ifempty HKLM "Software\${PRODUCT_NAME}"
    SetRegView lastused

done:
FunctionEnd
