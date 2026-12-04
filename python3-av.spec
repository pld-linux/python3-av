#
# Conditional build:
%bcond_without	tests	# unit tests

%define		module	av
Summary:	Pythonic bindings for FFmpeg libraries
Summary(pl.UTF-8):	Pythonowe wiązania do bibliotek FFmpeg
Name:		python3-%{module}
Version:	19.0.2
Release:	1
License:	BSD
Group:		Libraries/Python
#Source0Download: https://pypi.org/simple/av/
Source0:	https://files.pythonhosted.org/packages/source/a/av/%{module}-%{version}.tar.gz
# Source0-md5:	7d90824d1e3005492fc4124f60615885
Patch0:		tests-offline.patch
URL:		https://pyav.basswood.io/
# lowest FFmpeg in upstream CI (.github/workflows/smoke.yml)
BuildRequires:	ffmpeg-devel >= 8.1
BuildRequires:	pkgconfig
BuildRequires:	python3-Cython >= 3.3.0
BuildRequires:	python3-Cython < 4
BuildRequires:	python3-build
BuildRequires:	python3-devel >= 1:3.12
BuildRequires:	python3-installer
BuildRequires:	python3-setuptools >= 1:78.0
%if %{with tests}
BuildRequires:	python3-numpy
BuildRequires:	python3-pillow
BuildRequires:	python3-pytest
%endif
BuildRequires:	rpm-build >= 4.6
BuildRequires:	rpm-pythonprov
BuildRequires:	rpmbuild(macros) >= 2.044
Requires:	python3-modules >= 1:3.12
BuildRoot:	%{tmpdir}/%{name}-%{version}-root-%(id -u -n)

%description
PyAV is a Pythonic binding for the FFmpeg libraries. It aims to
provide all of the power and control of the underlying libraries,
while managing the gritty details as much as possible.

%description -l pl.UTF-8
PyAV to pythonowe wiązania do bibliotek FFmpeg. Ich celem jest
udostępnienie pełnych możliwości i kontroli, jakie dają te biblioteki,
przy jednoczesnym ukryciu jak największej części uciążliwych
szczegółów.

%prep
%setup -q -n %{module}-%{version}
%patch -P0 -p1

# regenerate the C sources with system Cython
%{__rm} -r src

%build
%py3_build_pyproject

%if %{with tests}
%{__python3} -m zipfile -e build-3/*.whl build-3-test
# run outside the source tree, whose av/ has no compiled modules
cp -pr tests build-3-test
cd build-3-test
# PLD ffmpeg uses librtmp, whose handshake ignores the interrupt callback
# and times out only after its own 30 s
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 \
PYTHONPATH=$(pwd) \
%{__python3} -m pytest tests \
	-k 'not test_start_encoding_honours_the_timeout'
cd ..
%endif

%install
rm -rf $RPM_BUILD_ROOT

%py3_install_pyproject

%clean
rm -rf $RPM_BUILD_ROOT

%files
%defattr(644,root,root,755)
%doc AUTHORS.rst LICENSE.txt README.md
%attr(755,root,root) %{_bindir}/pyav
%{py3_sitedir}/av
%{py3_sitedir}/av-%{version}.dist-info
