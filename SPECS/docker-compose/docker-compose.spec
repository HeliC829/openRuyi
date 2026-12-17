# SPDX-FileCopyrightText: (C) 2026 Institute of Software, Chinese Academy of Sciences (ISCAS)
# SPDX-FileCopyrightText: (C) 2026 openRuyi Project Contributors
#
# SPDX-License-Identifier: MulanPSL-2.0

%define _name           docker-compose
%define go_import_path  github.com/docker/compose/v5

Name:           docker-compose
Version:        5.8.1
Release:        %autorelease
Summary:        Docker CLI plugin for defining and running multi-container applications
License:        Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND ISC AND MIT AND MPL-2.0
URL:            https://github.com/docker/compose
#!RemoteAsset:  sha256:5ed75d95a0aface6495a2aefc0a46c1fb56d0889abdf0840dc02c372a2ae7430
Source0:        https://github.com/docker/compose/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
# The openSUSE Factory revision for Compose 5.8.1 matches upstream go mod vendor.
#!RemoteAsset:  sha256:05e61f21bf431e549aedcd125fd1cbc69de1cd67653ba4bbc1b998ca5babf014
Source1:        https://api.opensuse.org/public/source/openSUSE:Factory/docker-compose/vendor.tar.gz?rev=103#/%{name}-%{version}-vendor.tar.gz
BuildSystem:    golang

BuildOption(prep):  -n compose-%{version} -a 1

BuildRequires:  go >= 1.26.11
BuildRequires:  go-rpm-macros

Requires:       docker-cli

%description
Docker Compose defines services, networks and volumes in a YAML file.
Run docker compose or docker-compose to manage the application as a unit.

%build
export GO111MODULE=on GOTOOLCHAIN=local GOPROXY=off CGO_ENABLED=1
# The distribution's debugedit does not support Go's DWARF 5 output.
export GOEXPERIMENT=nodwarf5
%{__go} build -mod=vendor -trimpath -buildmode=pie \
    -ldflags "-X %{go_import_path}/internal.Version=v%{version}" -o %{name} ./cmd
mkdir vendor-licenses
find vendor -type f \( -iname 'license*' -o -iname 'copying*' -o -iname 'notice*' \) \
    -exec cp --parents '{}' vendor-licenses/ \;

%install -a
install -d %{buildroot}%{_libexecdir}/docker/cli-plugins
ln -sr %{buildroot}%{_bindir}/%{name} %{buildroot}%{_libexecdir}/docker/cli-plugins/%{name}

%check
export GO111MODULE=on GOTOOLCHAIN=local GOPROXY=off GOEXPERIMENT=nodwarf5
%ifarch riscv64
# The test expects the index digest, but its riscv64 manifest matches the host.
%define compose_test_skip -skip '^TestPlatformPinnedDigest$/^pinned_platform_digest_is_resolved_from_the_shared_inspect$'
%endif
%{__go} test -count=1 -mod=vendor -trimpath -buildmode=pie %{?compose_test_skip} ./...
./%{name} version --short | grep -Fx '%{version}'

%files
%doc README.md
%license LICENSE NOTICE vendor-licenses
%{_bindir}/%{name}
%{_libexecdir}/docker/cli-plugins/%{name}

%changelog
%autochangelog
