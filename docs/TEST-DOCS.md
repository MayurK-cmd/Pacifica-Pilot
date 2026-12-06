
PS D:\code\web3\pacifica-pilot> python -m pip install -e .
Obtaining file:///D:/code/web3/pacifica-pilot
  Installing build dependencies ... done
  Checking if build backend supports build_editable ... done
  Getting requirements to build editable ... done
  Preparing editable metadata (pyproject.toml) ... done
Requirement already satisfied: requests>=2.31.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (2.34.2)
Requirement already satisfied: solders>=0.21.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (0.27.1)
Requirement already satisfied: base58>=2.1.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (2.1.1)
Requirement already satisfied: anthropic>=0.25.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (0.116.0)
Requirement already satisfied: openai>=1.30.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (2.20.0)
Requirement already satisfied: google-generativeai>=0.5.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (0.8.6)
Requirement already satisfied: prompt-toolkit>=3.0.43 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (3.0.52)
Requirement already satisfied: rich>=13.7.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (14.3.2)
Requirement already satisfied: anyio<5,>=3.5.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (4.12.1)
Requirement already satisfied: distro<2,>=1.7.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (1.9.0)
Requirement already satisfied: docstring-parser<1,>=0.15 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (0.18.0)
Requirement already satisfied: httpx<1,>=0.25.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (0.28.1)
Requirement already satisfied: jiter<1,>=0.4.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (0.13.0)
Requirement already satisfied: pydantic<3,>=1.9.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (2.12.5)
Requirement already satisfied: sniffio in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (1.3.1)
Requirement already satisfied: typing-extensions<5,>=4.14 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (4.15.0)
Requirement already satisfied: idna>=2.8 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anyio<5,>=3.5.0->anthropic>=0.25.0->pacificapilot==0.1.0) (3.11)
Requirement already satisfied: certifi in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from httpx<1,>=0.25.0->anthropic>=0.25.0->pacificapilot==0.1.0) (2026.1.4)
Requirement already satisfied: httpcore==1.* in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from httpx<1,>=0.25.0->anthropic>=0.25.0->pacificapilot==0.1.0) (1.0.9)
Requirement already satisfied: h11>=0.16 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from httpcore==1.*->httpx<1,>=0.25.0->anthropic>=0.25.0->pacificapilot==0.1.0) (0.16.0)
Requirement already satisfied: annotated-types>=0.6.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pydantic<3,>=1.9.0->anthropic>=0.25.0->pacificapilot==0.1.0) (0.7.0)
Requirement already satisfied: pydantic-core==2.41.5 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pydantic<3,>=1.9.0->anthropic>=0.25.0->pacificapilot==0.1.0) (2.41.5)
Requirement already satisfied: typing-inspection>=0.4.2 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pydantic<3,>=1.9.0->anthropic>=0.25.0->pacificapilot==0.1.0) (0.4.2)
Requirement already satisfied: google-ai-generativelanguage==0.6.15 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (0.6.15)
Requirement already satisfied: google-api-core in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (2.31.0)
Requirement already satisfied: google-api-python-client in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (2.198.0)
Requirement already satisfied: google-auth>=2.15.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (2.49.1)
Requirement already satisfied: protobuf in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (5.29.6)
Requirement already satisfied: tqdm in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (4.67.3)
Requirement already satisfied: proto-plus<2.0.0dev,>=1.22.3 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-ai-generativelanguage==0.6.15->google-generativeai>=0.5.0->pacificapilot==0.1.0) (1.28.0)
Requirement already satisfied: googleapis-common-protos<2.0.0,>=1.63.2 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-core->google-generativeai>=0.5.0->pacificapilot==0.1.0) (1.75.0)
Requirement already satisfied: grpcio<2.0.0,>=1.41.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-core[grpc]!=2.0.*,!=2.1.*,!=2.10.*,!=2.2.*,!=2.3.*,!=2.4.*,!=2.5.*,!=2.6.*,!=2.7.*,!=2.8.*,!=2.9.*,<3.0.0dev,>=1.34.1->google-ai-generativelanguage==0.6.15->google-generativeai>=0.5.0->pacificapilot==0.1.0) (1.82.0)
Requirement already satisfied: grpcio-status<2.0.0,>=1.41.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-core[grpc]!=2.0.*,!=2.1.*,!=2.10.*,!=2.2.*,!=2.3.*,!=2.4.*,!=2.5.*,!=2.6.*,!=2.7.*,!=2.8.*,!=2.9.*,<3.0.0dev,>=1.34.1->google-ai-generativelanguage==0.6.15->google-generativeai>=0.5.0->pacificapilot==0.1.0) (1.71.2)
Requirement already satisfied: pyasn1-modules>=0.2.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-auth>=2.15.0->google-generativeai>=0.5.0->pacificapilot==0.1.0) (0.4.2)
Requirement already satisfied: cryptography>=38.0.3 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-auth>=2.15.0->google-generativeai>=0.5.0->pacificapilot==0.1.0) (46.0.6)
Requirement already satisfied: charset_normalizer<4,>=2 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from requests>=2.31.0->pacificapilot==0.1.0) (3.4.4)
Requirement already satisfied: urllib3<3,>=1.26 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from requests>=2.31.0->pacificapilot==0.1.0) (2.6.3)
Requirement already satisfied: cffi>=2.0.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from cryptography>=38.0.3->google-auth>=2.15.0->google-generativeai>=0.5.0->pacificapilot==0.1.0) (2.0.0)
Requirement already satisfied: pycparser in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from cffi>=2.0.0->cryptography>=38.0.3->google-auth>=2.15.0->google-generativeai>=0.5.0->pacificapilot==0.1.0) (3.0)
Requirement already satisfied: wcwidth in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from prompt-toolkit>=3.0.43->pacificapilot==0.1.0) (0.6.0)
Requirement already satisfied: pyasn1<0.7.0,>=0.6.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pyasn1-modules>=0.2.1->google-auth>=2.15.0->google-generativeai>=0.5.0->pacificapilot==0.1.0) (0.6.3)
Requirement already satisfied: markdown-it-py>=2.2.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from rich>=13.7.0->pacificapilot==0.1.0) (4.0.0)
Requirement already satisfied: pygments<3.0.0,>=2.13.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from rich>=13.7.0->pacificapilot==0.1.0) (2.19.2)
Requirement already satisfied: mdurl~=0.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from markdown-it-py>=2.2.0->rich>=13.7.0->pacificapilot==0.1.0) (0.1.2)
Requirement already satisfied: jsonalias==0.1.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from solders>=0.21.0->pacificapilot==0.1.0) (0.1.1)
Requirement already satisfied: colorama in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from tqdm->google-generativeai>=0.5.0->pacificapilot==0.1.0) (0.4.6)
Requirement already satisfied: httplib2<1.0.0,>=0.19.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-python-client->google-generativeai>=0.5.0->pacificapilot==0.1.0) (0.32.0)
Requirement already satisfied: google-auth-httplib2<1.0.0,>=0.2.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-python-client->google-generativeai>=0.5.0->pacificapilot==0.1.0) (0.4.0)
Requirement already satisfied: uritemplate<5,>=3.0.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-python-client->google-generativeai>=0.5.0->pacificapilot==0.1.0) (4.2.0)
Requirement already satisfied: pyparsing<4,>=3.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from httplib2<1.0.0,>=0.19.0->google-api-python-client->google-generativeai>=0.5.0->pacificapilot==0.1.0) (3.3.2)
Building wheels for collected packages: pacificapilot
  Building editable for pacificapilot (pyproject.toml) ... done
  Created wheel for pacificapilot: filename=pacificapilot-0.1.0-0.editable-py3-none-any.whl size=7722 sha256=2ab165edd20f4b08bc387e0cc486fce1cefe36ff53e4be6ce19560c2d937d3d3
  Stored in directory: C:\Users\mayur\AppData\Local\Temp\pip-ephem-wheel-cache-xjkb2j92\wheels\65\75\7e\0e55eee22d986b01e6f1cc17f2d12f9aff91dcc3a328a86a61
Successfully built pacificapilot
Installing collected packages: pacificapilot
  WARNING: The script pacifica.exe is installed in 'C:\Users\mayur\AppData\Local\Programs\Python\Python311\Scripts' which is not on PATH.
  Consider adding this directory to PATH or, if you prefer to suppress this warning, use --no-warn-script-location.
Successfully installed pacificapilot-0.1.0

[notice] A new release of pip is available: 26.0.1 -> 26.1.2
[notice] To update, run: C:\Users\mayur\AppData\Local\Programs\Python\Python311\python.exe -m pip install --upgrade pip
PS D:\code\web3\pacifica-pilot> pip install -e ".[dev]"
pip : The term 'pip' is not recognized as the name of a cmdlet, function, script file, or operable program. Check the spelling of
the name, or if a path was included, verify that the path is correct and try again.
At line:1 char:1
+ pip install -e ".[dev]"
+ ~~~
    + CategoryInfo          : ObjectNotFound: (pip:String) [], CommandNotFoundException
    + FullyQualifiedErrorId : CommandNotFoundException

PS D:\code\web3\pacifica-pilot> python -m pip install -e ".[dev]"
Obtaining file:///D:/code/web3/pacifica-pilot
  Installing build dependencies ... done
  Checking if build backend supports build_editable ... done
  Getting requirements to build editable ... done
  Preparing editable metadata (pyproject.toml) ... done
Requirement already satisfied: requests>=2.31.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (2.34.2)
Requirement already satisfied: solders>=0.21.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (0.27.1)
Requirement already satisfied: base58>=2.1.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (2.1.1)
Requirement already satisfied: anthropic>=0.25.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (0.116.0)
Requirement already satisfied: openai>=1.30.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (2.20.0)
Requirement already satisfied: google-generativeai>=0.5.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (0.8.6)
Requirement already satisfied: prompt-toolkit>=3.0.43 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (3.0.52)
Requirement already satisfied: rich>=13.7.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (14.3.2)
Requirement already satisfied: pytest>=7.4.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (9.1.1)
Requirement already satisfied: pytest-asyncio>=0.21.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (1.4.0)
Requirement already satisfied: pytest-randomly>=3.15.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (4.1.0)
Requirement already satisfied: responses>=0.24.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (0.26.2)
Requirement already satisfied: hypothesis>=6.92.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (6.156.1)
Requirement already satisfied: black>=23.0.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (26.5.1)
Requirement already satisfied: ruff>=0.1.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pacificapilot==0.1.0) (0.15.20)
Requirement already satisfied: anyio<5,>=3.5.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (4.12.1)
Requirement already satisfied: distro<2,>=1.7.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (1.9.0)
Requirement already satisfied: docstring-parser<1,>=0.15 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (0.18.0)
Requirement already satisfied: httpx<1,>=0.25.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (0.28.1)
Requirement already satisfied: jiter<1,>=0.4.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (0.13.0)
Requirement already satisfied: pydantic<3,>=1.9.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (2.12.5)
Requirement already satisfied: sniffio in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (1.3.1)
Requirement already satisfied: typing-extensions<5,>=4.14 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anthropic>=0.25.0->pacificapilot==0.1.0) (4.15.0)
Requirement already satisfied: idna>=2.8 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from anyio<5,>=3.5.0->anthropic>=0.25.0->pacificapilot==0.1.0) (3.11)
Requirement already satisfied: certifi in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from httpx<1,>=0.25.0->anthropic>=0.25.0->pacificapilot==0.1.0) (2026.1.4)
Requirement already satisfied: httpcore==1.* in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from httpx<1,>=0.25.0->anthropic>=0.25.0->pacificapilot==0.1.0) (1.0.9)
Requirement already satisfied: h11>=0.16 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from httpcore==1.*->httpx<1,>=0.25.0->anthropic>=0.25.0->pacificapilot==0.1.0) (0.16.0)
Requirement already satisfied: annotated-types>=0.6.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pydantic<3,>=1.9.0->anthropic>=0.25.0->pacificapilot==0.1.0) (0.7.0)
Requirement already satisfied: pydantic-core==2.41.5 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pydantic<3,>=1.9.0->anthropic>=0.25.0->pacificapilot==0.1.0) (2.41.5)
Requirement already satisfied: typing-inspection>=0.4.2 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pydantic<3,>=1.9.0->anthropic>=0.25.0->pacificapilot==0.1.0) (0.4.2)
Requirement already satisfied: click>=8.0.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from black>=23.0.0->pacificapilot==0.1.0) (8.3.1)
Requirement already satisfied: mypy-extensions>=0.4.3 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from black>=23.0.0->pacificapilot==0.1.0) (1.1.0)
Requirement already satisfied: packaging>=22.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from black>=23.0.0->pacificapilot==0.1.0) (26.0)
Requirement already satisfied: pathspec>=1.0.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from black>=23.0.0->pacificapilot==0.1.0) (1.0.4)
Requirement already satisfied: platformdirs>=2 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from black>=23.0.0->pacificapilot==0.1.0) (4.10.0)
Requirement already satisfied: pytokens~=0.4.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from black>=23.0.0->pacificapilot==0.1.0) (0.4.1)
Requirement already satisfied: colorama in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from click>=8.0.0->black>=23.0.0->pacificapilot==0.1.0) (0.4.6)
Requirement already satisfied: google-ai-generativelanguage==0.6.15 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (0.6.15)
Requirement already satisfied: google-api-core in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (2.31.0)
Requirement already satisfied: google-api-python-client in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (2.198.0)
Requirement already satisfied: google-auth>=2.15.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (2.49.1)
Requirement already satisfied: protobuf in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (5.29.6)
Requirement already satisfied: tqdm in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-generativeai>=0.5.0->pacificapilot==0.1.0) (4.67.3)
Requirement already satisfied: proto-plus<2.0.0dev,>=1.22.3 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-ai-generativelanguage==0.6.15->google-generativeai>=0.5.0->pacificapilot==0.1.0) (1.28.0)
Requirement already satisfied: googleapis-common-protos<2.0.0,>=1.63.2 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-core->google-generativeai>=0.5.0->pacificapilot==0.1.0) (1.75.0)
Requirement already satisfied: grpcio<2.0.0,>=1.41.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-core[grpc]!=2.0.*,!=2.1.*,!=2.10.*,!=2.2.*,!=2.3.*,!=2.4.*,!=2.5.*,!=2.6.*,!=2.7.*,!=2.8.*,!=2.9.*,<3.0.0dev,>=1.34.1->google-ai-generativelanguage==0.6.15->google-generativeai>=0.5.0->pacificapilot==0.1.0) (1.82.0)
Requirement already satisfied: grpcio-status<2.0.0,>=1.41.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-core[grpc]!=2.0.*,!=2.1.*,!=2.10.*,!=2.2.*,!=2.3.*,!=2.4.*,!=2.5.*,!=2.6.*,!=2.7.*,!=2.8.*,!=2.9.*,<3.0.0dev,>=1.34.1->google-ai-generativelanguage==0.6.15->google-generativeai>=0.5.0->pacificapilot==0.1.0) (1.71.2)
Requirement already satisfied: pyasn1-modules>=0.2.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-auth>=2.15.0->google-generativeai>=0.5.0->pacificapilot==0.1.0) (0.4.2)
Requirement already satisfied: cryptography>=38.0.3 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-auth>=2.15.0->google-generativeai>=0.5.0->pacificapilot==0.1.0) (46.0.6)
Requirement already satisfied: charset_normalizer<4,>=2 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from requests>=2.31.0->pacificapilot==0.1.0) (3.4.4)
Requirement already satisfied: urllib3<3,>=1.26 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from requests>=2.31.0->pacificapilot==0.1.0) (2.6.3)
Requirement already satisfied: cffi>=2.0.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from cryptography>=38.0.3->google-auth>=2.15.0->google-generativeai>=0.5.0->pacificapilot==0.1.0) (2.0.0)
Requirement already satisfied: pycparser in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from cffi>=2.0.0->cryptography>=38.0.3->google-auth>=2.15.0->google-generativeai>=0.5.0->pacificapilot==0.1.0) (3.0)
Requirement already satisfied: sortedcontainers<3.0.0,>=2.1.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from hypothesis>=6.92.0->pacificapilot==0.1.0) (2.4.0)
Requirement already satisfied: wcwidth in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from prompt-toolkit>=3.0.43->pacificapilot==0.1.0) (0.6.0)
Requirement already satisfied: pyasn1<0.7.0,>=0.6.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pyasn1-modules>=0.2.1->google-auth>=2.15.0->google-generativeai>=0.5.0->pacificapilot==0.1.0) (0.6.3)
Requirement already satisfied: iniconfig>=1.0.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pytest>=7.4.0->pacificapilot==0.1.0) (2.3.0)
Requirement already satisfied: pluggy<2,>=1.5 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pytest>=7.4.0->pacificapilot==0.1.0) (1.6.0)
Requirement already satisfied: pygments>=2.7.2 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from pytest>=7.4.0->pacificapilot==0.1.0) (2.19.2)
Requirement already satisfied: pyyaml in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from responses>=0.24.0->pacificapilot==0.1.0) (6.0.3)
Requirement already satisfied: markdown-it-py>=2.2.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from rich>=13.7.0->pacificapilot==0.1.0) (4.0.0)
Requirement already satisfied: mdurl~=0.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from markdown-it-py>=2.2.0->rich>=13.7.0->pacificapilot==0.1.0) (0.1.2)
Requirement already satisfied: jsonalias==0.1.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from solders>=0.21.0->pacificapilot==0.1.0) (0.1.1)
Requirement already satisfied: httplib2<1.0.0,>=0.19.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-python-client->google-generativeai>=0.5.0->pacificapilot==0.1.0) (0.32.0)
Requirement already satisfied: google-auth-httplib2<1.0.0,>=0.2.0 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-python-client->google-generativeai>=0.5.0->pacificapilot==0.1.0) (0.4.0)
Requirement already satisfied: uritemplate<5,>=3.0.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from google-api-python-client->google-generativeai>=0.5.0->pacificapilot==0.1.0) (4.2.0)
Requirement already satisfied: pyparsing<4,>=3.1 in C:\Users\mayur\AppData\Local\Programs\Python\Python311\Lib\site-packages (from httplib2<1.0.0,>=0.19.0->google-api-python-client->google-generativeai>=0.5.0->pacificapilot==0.1.0) (3.3.2)
Building wheels for collected packages: pacificapilot
  Building editable for pacificapilot (pyproject.toml) ... done
  Created wheel for pacificapilot: filename=pacificapilot-0.1.0-0.editable-py3-none-any.whl size=7722 sha256=ebd1018fda4108caf7c994e8d54a896ce260f321c72cb756b235b6d61a470f1b
  Stored in directory: C:\Users\mayur\AppData\Local\Temp\pip-ephem-wheel-cache-6pgdj7f2\wheels\65\75\7e\0e55eee22d986b01e6f1cc17f2d12f9aff91dcc3a328a86a61
Successfully built pacificapilot
Installing collected packages: pacificapilot
  Attempting uninstall: pacificapilot
    Found existing installation: pacificapilot 0.1.0
    Uninstalling pacificapilot-0.1.0:
      Successfully uninstalled pacificapilot-0.1.0
  WARNING: The script pacifica.exe is installed in 'C:\Users\mayur\AppData\Local\Programs\Python\Python311\Scripts' which is not on PATH.
  Consider adding this directory to PATH or, if you prefer to suppress this warning, use --no-warn-script-location.
Successfully installed pacificapilot-0.1.0

[notice] A new release of pip is available: 26.0.1 -> 26.1.2
[notice] To update, run: C:\Users\mayur\AppData\Local\Programs\Python\Python311\python.exe -m pip install --upgrade pip
PS D:\code\web3\pacifica-pilot> pacifica
pacifica : The term 'pacifica' is not recognized as the name of a cmdlet, function, script file, or operable program. Check the
spelling of the name, or if a path was included, verify that the path is correct and try again.
At line:1 char:1
+ pacifica
+ ~~~~~~~~
    + CategoryInfo          : ObjectNotFound: (pacifica:String) [], CommandNotFoundException
    + FullyQualifiedErrorId : CommandNotFoundException

PS D:\code\web3\pacifica-pilot> python -m pacifica
C:\Users\mayur\AppData\Local\Programs\Python\Python311\python.exe: No module named pacifica