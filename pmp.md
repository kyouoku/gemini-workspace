# シミュレーション実行環境ドキュメント (`pmp`)

## 1. システム・ハードウェア基本情報

* **ホスト名**: `Tomita-PC`
* **機種**: HP Z840 Workstation
* **プロセッサ (CPU)**: Intel(R) Xeon(R) CPU E5-2687W v3 @ 3.10GHz (2 processors / デュアルソケット構成：計20物理コア・40スレッド)
* **実装メモリ (RAM)**: 128 GB (DDR4 2133 MHz)
* **グラフィックスカード (GPU)**: NVIDIA Quadro K2200 (4 GB)
* **ストレージ容量**: 3.64 TB
* **作業ディレクトリ**: `/home/utlab/noguchi/test` (WSL / Linux環境)
* **Conda環境名**: `pmp` (`/root/anaconda3/envs/pmp`)
* **Pythonバージョン**: `3.10.6` (`conda-forge`)

## 2. 電磁界シミュレーション・主要パッケージ構成

本環境には、MPI並列対応の **PyMeep** および **MPB** をはじめ、仕様書のシミュレーションに必要なコアライブラリが導入されています。

| カテゴリ | パッケージ名 | バージョン | ビルド / 備考 | 
| ----- | ----- | ----- | ----- | 
| **FDTDソルバー** | `pymeep` | `1.24.0` | `mpi_mpich_py310h1234567_1` (MPICH並列対応) | 
| **固有値・バンド計算** | `mpb` | `1.11.1` | `mpi_mpich_h6f879dd_4` (Phase 1 バンド計算用) | 
| **共振モード抽出** | `harminv` | `1.4.1` | `hbf3b5f1_1007` (Q値・共振周波数抽出) | 
| **MPI並列通信** | `mpich` / `mpi4py` | `4.0.2` / `3.1.3` | マルチコア並列実行 (`mpirun`) 対応 | 
| **HDF5入出力** | `hdf5` / `h5py` | `1.12.1` / `3.7.0` | `mpi_mpich` 対応ビルド | 
| **GDSIIレイアウト** | `gdstk` / `libgdsii` | `1.0.1` / `0.21` | Phase 4 リソグラフィマスク出力用 | 
| **数値計算・可視化** | `numpy` / `matplotlib` | `1.23.2` / `3.5.3` | 配列計算・プロット生成 | 
| **データ処理** | `pandas` | `1.4.3` | CSV・テーブルデータ管理 | 

## 3. 全インストール済みパッケージ一覧 (`conda list`)

```
# packages in environment at /root/anaconda3/envs/pmp:
#
# Name                    Version                   Build  Channel
_libgcc_mutex             0.1                 conda_forge    conda-forge
_openmp_mutex             4.5                       2_gnu    conda-forge
alsa-lib                  1.2.8                h166bdaf_0    conda-forge
aom                       3.5.0                h27087fc_0    conda-forge
asttokens                 3.0.2                    pypi_0    pypi
attr                      2.5.1                h166bdaf_1    conda-forge
blas                      1.0                    openblas
bottleneck                1.3.5           py310ha9d4c09_0
bzip2                     1.0.8                h7f98852_4    conda-forge
c-ares                    1.18.1               h7f98852_0    conda-forge
ca-certificates           2023.7.22            hbcca054_0    conda-forge
cached-property           1.5.2                hd8ed1ab_1    conda-forge
cached_property           1.5.2              pyha770c72_1    conda-forge
cairo                     1.16.0            ha61ee94_1014    conda-forge
comm                      0.2.3                    pypi_0    pypi
cycler                    0.11.0                   pypi_0    pypi
dbus                      1.13.6               h5008d03_3    conda-forge
debugpy                   1.8.21                   pypi_0    pypi
decorator                 5.3.1                    pypi_0    pypi
environment-kernels       1.1.1                    pypi_0    pypi
exceptiongroup            1.3.1                    pypi_0    pypi
executing                 2.2.1                    pypi_0    pypi
expat                     2.5.0                hcb278e6_1    conda-forge
ffmpeg                    4.4.2           gpl_h8dda1f0_112    conda-forge
fftw                      3.3.10          mpi_mpich_hde2e182_3    conda-forge
font-ttf-dejavu-sans-mono 2.37                 hab24e00_0    conda-forge
font-ttf-inconsolata      3.000                h77eed37_0    conda-forge
font-ttf-source-code-pro  2.038                h77eed37_0    conda-forge
font-ttf-ubuntu           0.83                 hab24e00_0    conda-forge
fontconfig                2.14.2               h14ed4e7_0    conda-forge
fonts-conda-ecosystem     1                             0    conda-forge
fonts-conda-forge         1                             0    conda-forge
fonttools                 4.37.1                   pypi_0    pypi
freeglut                  3.2.2                h9c3ff4c_1    conda-forge
freetype                  2.12.1               hca18f0e_1    conda-forge
gdstk                     1.0.1                    pypi_0    pypi
gettext                   0.21.1               h27087fc_0    conda-forge
glib                      2.76.4               hfc55251_0    conda-forge
glib-tools                2.76.4               hfc55251_0    conda-forge
gmp                       6.2.1                h58526e2_0    conda-forge
gnutls                    3.7.8                hf3e180e_0    conda-forge
graphite2                 1.3.13            h58526e2_1001    conda-forge
gsl                       2.7                  he838d99_0    conda-forge
gst-plugins-base          1.21.3               h4243ec0_1    conda-forge
gstreamer                 1.21.3               h25f0c4b_1    conda-forge
gstreamer-orc             0.4.34               hd590300_0    conda-forge
h5py                      3.7.0           mpi_mpich_py310h5c92990_0    conda-forge
harfbuzz                  5.3.0                h418a68e_0    conda-forge
harminv                   1.4.1             hbf3b5f1_1007    conda-forge
hdf5                      1.12.1          mpi_mpich_h5d83325_4    conda-forge
icu                       70.1                 h27087fc_0    conda-forge
ipykernel                 7.3.0                    pypi_0    pypi
ipython                   8.39.0                   pypi_0    pypi
jack                      1.9.22               h11f4161_0    conda-forge
jasper                    2.0.33               h0ff4b12_1    conda-forge
jedi                      0.20.0                   pypi_0    pypi
jpeg                      9e                   h0b41bf4_3    conda-forge
jupyter-client            8.9.1                    pypi_0    pypi
jupyter-core              5.9.1                    pypi_0    pypi
keyutils                  1.6.1                h166bdaf_0    conda-forge
kiwisolver                1.4.4                    pypi_0    pypi
krb5                      1.19.3               h08a2579_0    conda-forge
lame                      3.100             h166bdaf_1003    conda-forge
ld_impl_linux-64          2.36.1               hea4e1c9_2    conda-forge
lerc                      4.0.0                h27087fc_0    conda-forge
libblas                   3.9.0           16_linux64_openblas    conda-forge
libcap                    2.67                 he9d0100_0    conda-forge
libcblas                  3.9.0           16_linux64_openblas    conda-forge
libclang                  15.0.7          default_h7634d5b_3    conda-forge
libclang13                15.0.7          default_h9986a30_3    conda-forge
libctl                    4.5.1                h7f98852_0    conda-forge
libcups                   2.3.3                h3e49a29_2    conda-forge
libcurl                   7.83.1               h2283fc2_0    conda-forge
libdb                     6.2.32               h9c3ff4c_0    conda-forge
libdeflate                1.14                 h166bdaf_0    conda-forge
libdrm                    2.4.114              h166bdaf_0    conda-forge
libedit                   3.1.20191231         he28a2e2_2    conda-forge
libev                     4.33                 h516909a_1    conda-forge
libevent                  2.1.10               h28343ad_4    conda-forge
libexpat                  2.5.0                hcb278e6_1    conda-forge
libffi                    3.4.2                h7f98852_5    conda-forge
libflac                   1.4.3                h59595ed_0    conda-forge
libgcc-ng                 12.1.0              h8d9b700_16    conda-forge
libgcrypt                 1.10.1               h166bdaf_0    conda-forge
libgdsii                  0.21                 h4bd325d_4    conda-forge
libgfortran-ng            12.1.0              h69a702a_16    conda-forge
libgfortran5              12.1.0              hdcd56e2_16    conda-forge
libglib                   2.76.4               hebfc3b9_0    conda-forge
libglu                    9.0.0             he1b5a44_1001    conda-forge
libgomp                   12.1.0              h8d9b700_16    conda-forge
libgpg-error              1.47                 h71f35ed_0    conda-forge
libiconv                  1.17                 h166bdaf_0    conda-forge
libidn2                   2.3.4                h166bdaf_0    conda-forge
liblapack                 3.9.0           16_linux64_openblas    conda-forge
liblapacke                3.9.0           16_linux64_openblas    conda-forge
libllvm15                 15.0.7               hadd5161_1    conda-forge
libnghttp2                1.47.0               hff17c54_1    conda-forge
libnsl                    2.0.0                h7f98852_0    conda-forge
libogg                    1.3.4                h7f98852_1    conda-forge
libopenblas               0.3.21          pthreads_h78a6416_2    conda-forge
libopencv                 4.6.0           py310he663ad9_2    conda-forge
libopus                   1.3.1                h7f98852_1    conda-forge
libpciaccess              0.17                 h166bdaf_0    conda-forge
libpng                    1.6.39               h753d276_0    conda-forge
libpq                     15.1                 h67c24c5_1    conda-forge
libprotobuf               3.20.3               h3eb15da_0    conda-forge
libsndfile                1.2.2                hbc2eb40_0    conda-forge
libsqlite                 3.43.0               h2797004_0    conda-forge
libssh2                   1.10.0               hf14f497_3    conda-forge
libstdcxx-ng              12.1.0              ha89aaad_16    conda-forge
libsystemd0               253                  h8c4010b_1    conda-forge
libtasn1                  4.19.0               h166bdaf_0    conda-forge
libtiff                   4.4.0                h82bc61c_5    conda-forge
libtool                   2.4.7                h27087fc_0    conda-forge
libudev1                  253                  h0b41bf4_1    conda-forge
libunistring              0.9.10               h7f98852_0    conda-forge
libuuid                   2.32.1            h7f98852_1000    conda-forge
libva                     2.18.0               h0b41bf4_0    conda-forge
libvorbis                 1.3.7                h9c3ff4c_0    conda-forge
libvpx                    1.11.0               h9c3ff4c_3    conda-forge
libwebp-base              1.3.1                hd590300_0    conda-forge
libxcb                    1.13              h7f98852_1004    conda-forge
libxkbcommon              1.5.0                h79f4944_0    conda-forge
libxml2                   2.10.3               hca2bb57_4    conda-forge
libzlib                   1.2.13               hd590300_5    conda-forge
lz4-c                     1.9.4                hcb278e6_0    conda-forge
matplotlib                3.5.3                    pypi_0    pypi
matplotlib-inline         0.2.2                    pypi_0    pypi
mpb                       1.11.1          mpi_mpich_h6f879dd_4    conda-forge
mpg123                    1.31.3               hcb278e6_0    conda-forge
mpi                       1.0                       mpich    conda-forge
mpi4py                    3.1.3           py310h37cc914_2    conda-forge
mpich                     4.0.2              h846660c_100    conda-forge
mysql-common              8.0.33               hf1915f5_2    conda-forge
mysql-libs                8.0.33               hca2cd23_2    conda-forge
ncurses                   6.3                  h27087fc_1    conda-forge
nest-asyncio2             1.7.2                    pypi_0    pypi
nettle                    3.8.1                hc379101_1    conda-forge
nspr                      4.35                 h27087fc_0    conda-forge
nss                       3.92                 h1d7d5a4_0    conda-forge
numexpr                   2.8.3           py310h757a811_0
numpy                     1.23.2          py310h53a5b5f_0    conda-forge
opencv                    4.6.0           py310hff52083_2    conda-forge
openh264                  2.3.1                hcb278e6_2    conda-forge
openssl                   3.1.2                hd590300_0    conda-forge
p11-kit                   0.24.1               hc5aa10d_0    conda-forge
packaging                 26.2                     pypi_0    pypi
pandas                    1.4.3           py310h6a678d5_0
parso                     0.8.7                    pypi_0    pypi
pcre2                     10.40                hc3806b6_0    conda-forge
pexpect                   4.9.0                    pypi_0    pypi
pillow                    9.2.0                    pypi_0    pypi
pip                       22.2.2             pyhd8ed1ab_0    conda-forge
pixman                    0.40.0               h36c2ea0_0    conda-forge
platformdirs              4.11.0                   pypi_0    pypi
prompt-toolkit            3.0.52                   pypi_0    pypi
psutil                    7.2.2                    pypi_0    pypi
pthread-stubs             0.4               h36c2ea0_1001    conda-forge
ptyprocess                0.7.0                    pypi_0    pypi
pulseaudio                16.1                 hcb278e6_3    conda-forge
pulseaudio-client         16.1                 h5195f5e_3    conda-forge
pulseaudio-daemon         16.1                 ha8d29e2_3    conda-forge
pure-eval                 0.2.3                    pypi_0    pypi
py-opencv                 4.6.0           py310hfdc917e_2    conda-forge
pygments                  2.20.0                   pypi_0    pypi
pymeep                    1.24.0          mpi_mpich_py310h1234567_1    conda-forge
pyparsing                 3.0.9           py310h06a4308_0
python                    3.10.6          ha86cf86_0_cpython    conda-forge
python-dateutil           2.8.2              pyhd3eb1b0_0
python_abi                3.10                    2_cp310    conda-forge
pytz                      2022.1          py310h06a4308_0
pyzmq                     27.1.0                   pypi_0    pypi
qt-main                   5.15.6               hafeba50_4    conda-forge
readline                  8.1.2                h0f457ee_0    conda-forge
setuptools                65.3.0             pyhd8ed1ab_1    conda-forge
six                       1.16.0             pyhd3eb1b0_1
stack-data                0.6.3                    pypi_0    pypi
svt-av1                   1.4.1                hcb278e6_0    conda-forge
tk                        8.6.12               h27826a3_0    conda-forge
tornado                   6.5.7                    pypi_0    pypi
traitlets                 5.15.1                   pypi_0    pypi
typing-extensions         4.16.0                   pypi_0    pypi
tzdata                    2022c                h191b570_0    conda-forge
wcwidth                   0.8.2                    pypi_0    pypi
wheel                     0.37.1             pyhd8ed1ab_0    conda-forge
x264                      1!164.3095           h166bdaf_2    conda-forge
x265                      3.5                  h924138e_3    conda-forge
xcb-util                  0.4.0                h166bdaf_0    conda-forge
xcb-util-image            0.4.0                h166bdaf_0    conda-forge
xcb-util-keysyms          0.4.0                h166bdaf_0    conda-forge
xcb-util-renderutil       0.3.9                h166bdaf_0    conda-forge
xcb-util-wm               0.4.1                h166bdaf_0    conda-forge
xorg-fixesproto           5.0               h7f98852_1002    conda-forge
xorg-inputproto           2.3.2             h7f98852_1002    conda-forge
xorg-kbproto              1.0.7             h7f98852_1002    conda-forge
xorg-libice               1.0.10               h7f98852_0    conda-forge
xorg-libsm                1.2.3             hd9c2040_1000    conda-forge
xorg-libx11               1.8.4                h0b41bf4_0    conda-forge
xorg-libxau               1.0.11               hd590300_0    conda-forge
xorg-libxdmcp             1.1.3                h7f98852_0    conda-forge
xorg-libxext              1.3.4                h0b41bf4_2    conda-forge
xorg-libxfixes            5.0.3             h7f98852_1004    conda-forge
xorg-libxi                1.7.10               h7f98852_0    conda-forge
xorg-libxrender           0.9.10            h7f98852_1003    conda-forge
xorg-renderproto          0.11.1            h7f98852_1002    conda-forge
xorg-xextproto            7.3.0             h0b41bf4_1003    conda-forge
xorg-xproto               7.0.31            h7f98852_1007    conda-forge
xz                        5.2.6                h166bdaf_0    conda-forge
zlib                      1.2.13               hd590300_5    conda-forge
zstd                      1.5.5                hfc55251_0    conda-forge
```