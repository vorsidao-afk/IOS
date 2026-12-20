# Theos 版（可选）：THEOS=/opt/theos make package install
TARGET := iphone:clang:latest:15.0
ARCHS  := arm64
INSTALL_TARGET_PROCESSES := ReplicaProbe

include $(THEOS)/makefiles/common.mk

APPLICATION_NAME = ReplicaProbe
ReplicaProbe_FILES = app/main.m app/WECollect.m
ReplicaProbe_FRAMEWORKS = UIKit Foundation Security
ReplicaProbe_CFLAGS = -fobjc-arc -Iapp
ReplicaProbe_CODESIGN_FLAGS = -S

include $(THEOS_MAKE_PATH)/application.mk
