; SPDX-License-Identifier: GPL-3.0-or-later
; ZooT-PC NSIS Installer
; Creates a proper Windows installer with uninstaller, Start Menu shortcuts,
; and optional desktop shortcut. Portable ZIP remains the primary distribution.

!include LogicLib.nsh
!include FileFunc.nsh
!include x64.nsh
!include MUI2.nsh

; -----------------------------------------------------------------------------
; Configuration
; -----------------------------------------------------------------------------
!define APP_NAME "ZooT-PC"
!define APP_VERSION "1.01"
!define APP_PUBLISHER "AjncSystem"
!define APP_URL "https://github.com/AjncSystem/ZooT-PC"
!define APP_EXE "ZooT.exe"

; Output
OutFile "ZooT-PC-Setup-${APP_VERSION}.exe"
InstallDir "$LOCALAPPDATA\${APP_NAME}"
InstallDirRegKey HKCU "Software\${APP_NAME}" "InstallDir"

; Request admin only if installing to Program Files (not default)
RequestExecutionLevel user

; Unicode
Unicode true

; Compression
SetCompressor /SOLID lzma
SetCompressorDictSize 32

; -----------------------------------------------------------------------------
; Modern UI Pages
; -----------------------------------------------------------------------------
!define MUI_ABORTWARNING
!define MUI_ICON "${NSISDIR}\Contrib\Graphics\Icons\modern-install.ico"
!define MUI_UNICON "${NSISDIR}\Contrib\Graphics\Icons\modern-uninstall.ico"

!define MUI_WELCOMEPAGE_TITLE "Bem-vindo ao instalador do ZooT-PC"
!define MUI_WELCOMEPAGE_TEXT "Este assistente instalará o ZooT-PC no seu computador.\n\nO ZooT-PC é um port para PC de The Legend of Zelda: Ocarina of Time (Nintendo Switch 2), construído sobre o Lichii."

!define MUI_LICENSEPAGE_TEXT_TOP "Por favor, leia a licença antes de continuar."
!define MUI_LICENSEPAGE_TEXT_BOTTOM "Você deve aceitar os termos para instalar."
!insertmacro MUI_PAGE_LICENSE "licenses\ZooT-PC-GPL-3.0.txt"

!define MUI_DIRECTORYPAGE_TEXT_TOP "Escolha a pasta de instalação:"
!define MUI_DIRECTORYPAGE_TEXT_DESTINATION "Pasta de destino"
!define MUI_DIRECTORYPAGE_VARIABLE InstallDir
!insertmacro MUI_PAGE_DIRECTORY

!define MUI_COMPONENTSPAGE_TEXT_TOP "Selecione os componentes a instalar:"
!define MUI_COMPONENTSPAGE_TEXT_COMPLIST "Componentes disponíveis:"
!define MUI_COMPONENTSPAGE_SMALLDESC
!insertmacro MUI_PAGE_COMPONENTS

!define MUI_INSTFILESPAGE_TEXT_INSTALLING "Instalando ${APP_NAME}..."
!define MUI_INSTFILESPAGE_TEXT_FINISHED "Instalação concluída."
!insertmacro MUI_PAGE_INSTFILES

!define MUI_FINISHPAGE_TITLE "Instalação concluída"
!define MUI_FINISHPAGE_TEXT "O ZooT-PC foi instalado com sucesso."
!define MUI_FINISHPAGE_SHOWREADME "README-ZooT.txt"
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_UNPAGE_WELCOME
!define MUI_UNWELCOMEPAGE_TITLE "Desinstalar ${APP_NAME}"
!define MUI_UNWELCOMEPAGE_TEXT "Este assistente removerá o ZooT-PC do seu computador."
!insertmacro MUI_UNPAGE_CONFIRM
!define MUI_UNCONFIRMPAGE_TITLE "Confirmar desinstalação"
!define MUI_UNCONFIRMPAGE_TEXT "Tem certeza que deseja remover o ZooT-PC?\n\nSeus saves, configurações e shaders em ${APPDATA}\${APP_NAME}\user NÃO serão removidos."
!insertmacro MUI_UNPAGE_INSTFILES
!define MUI_UNINSTFILESPAGE_TEXT_REMOVING "Removendo ${APP_NAME}..."
!define MUI_UNINSTFILESPAGE_TEXT_FINISHED "Desinstalação concluída."
!insertmacro MUI_UNPAGE_FINISH
!define MUI_UNFINISHPAGE_TITLE "Desinstalação concluída"
!define MUI_UNFINISHPAGE_TEXT "${APP_NAME} foi removido do seu computador.\n\nSeus dados pessoais (saves, configurações, shaders) foram preservados em ${APPDATA}\${APP_NAME}\user."

!insertmacro MUI_LANGUAGE "PortugueseBR"
!insertmacro MUI_LANGUAGE "English"

; -----------------------------------------------------------------------------
; Components
; -----------------------------------------------------------------------------
!define COMP_MAIN 0
!define COMP_SHORTCUTS 1
!define COMP_DESKTOP 2

Section "Arquivos do programa (obrigatório)" SecMain
  SectionIn RO
  SetOutPath $INSTDIR
  File /r "dist\ZooT-PC\*"
  WriteRegStr HKCU "Software\${APP_NAME}" "InstallDir" $INSTDIR
  WriteRegStr HKCU "Software\${APP_NAME}" "Version" "${APP_VERSION}"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Atalhos no Menu Iniciar" SecShortcuts
  SectionIn ${COMP_SHORTCUTS}
  CreateDirectory "$SMPROGRAMS\${APP_NAME}"
  CreateShortCut "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}" "" "$INSTDIR\${APP_EXE}" 0
  CreateShortCut "$SMPROGRAMS\${APP_NAME}\Desinstalar.lnk" "$INSTDIR\Uninstall.exe" "" "$INSTDIR\Uninstall.exe" 0
  CreateShortCut "$SMPROGRAMS\${APP_NAME}\Pasta do usuário.lnk" "$INSTDIR\user" "" "shell32.dll" 3
SectionEnd

Section "Atalho na Área de trabalho" SecDesktop
  SectionIn ${COMP_DESKTOP}
  CreateShortCut "$DESKTOP\${APP_NAME}.lnk" "$INSTDIR\${APP_EXE}" "" "$INSTDIR\${APP_EXE}" 0
SectionEnd

; -----------------------------------------------------------------------------
; Installer Functions
; -----------------------------------------------------------------------------
Function .onInit
  ; Check if already installed
  ReadRegStr $0 HKCU "Software\${APP_NAME}" "InstallDir"
  StrCmp $0 "" 0 AlreadyInstalled
  Goto Done

  AlreadyInstalled:
  MessageBox MB_YESNO|MB_ICONQUESTION \
    "${APP_NAME} já está instalado em:$0$\n$\nDeseja reinstalar (sobrescrever)?" IDYES Reinstall
  Abort

  Reinstall:
  ; Continue with install

  Done:
FunctionEnd

Function .onInstSuccess
  ; Register uninstaller in Windows "Apps & Features"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
    "DisplayName" "${APP_NAME} ${APP_VERSION}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
    "UninstallString" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
    "DisplayVersion" "${APP_VERSION}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
    "Publisher" "${APP_PUBLISHER}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
    "URLInfoAbout" "${APP_URL}"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
    "NoModify" "1"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
    "NoRepair" "1"
  WriteRegDWORD HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}" \
    "EstimatedSize" 0
FunctionEnd

; -----------------------------------------------------------------------------
; Uninstaller
; -----------------------------------------------------------------------------
Section Uninstall
  ; Remove program files (but KEEP user folder)
  RMDir /r "$INSTDIR\launcher"
  RMDir /r "$INSTDIR\streamline"
  RMDir /r "$INSTDIR\licenses"
  Delete "$INSTDIR\${APP_EXE}"
  Delete "$INSTDIR\eden-cli.exe"
  Delete "$INSTDIR\nx2_switches.txt"
  Delete "$INSTDIR\zoot-pipeline-states.bin"
  Delete "$INSTDIR\README-ZooT.txt"
  Delete "$INSTDIR\msvcp140.dll"
  Delete "$INSTDIR\msvcp140_1.dll"
  Delete "$INSTDIR\msvcp140_2.dll"
  Delete "$INSTDIR\msvcp140_atomic_wait.dll"
  Delete "$INSTDIR\msvcp140_codecvt_ids.dll"
  Delete "$INSTDIR\vcruntime140.dll"
  Delete "$INSTDIR\vcruntime140_1.dll"
  Delete "$INSTDIR\Uninstall.exe"

  ; Remove Start Menu shortcuts
  Delete "$SMPROGRAMS\${APP_NAME}\${APP_NAME}.lnk"
  Delete "$SMPROGRAMS\${APP_NAME}\Desinstalar.lnk"
  Delete "$SMPROGRAMS\${APP_NAME}\Pasta do usuário.lnk"
  RMDir "$SMPROGRAMS\${APP_NAME}"

  ; Remove Desktop shortcut
  Delete "$DESKTOP\${APP_NAME}.lnk"

  ; Remove uninstaller registry entries
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APP_NAME}"
  DeleteRegKey HKCU "Software\${APP_NAME}"

  ; Remove empty install dir (user folder remains if not empty)
  RMDir "$INSTDIR"
SectionEnd

Function un.onInit
  ; Confirm before uninstalling
  MessageBox MB_YESNO|MB_ICONQUESTION \
    "Tem certeza que deseja desinstalar ${APP_NAME}?$\n$\nSeus saves, configurações e shaders em:\n$APPDATA\${APP_NAME}\user$\nNÃO serão removidos." IDYES Continue
  Abort

  Continue:
FunctionEnd