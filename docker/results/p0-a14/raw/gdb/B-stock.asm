
results/B-stock.elf:	file format elf64-x86-64

Disassembly of section .text:

0000000008b497c0 <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE>:
 8b497c0: 48 85 f6                     	testq	%rsi, %rsi
 8b497c3: 0f 84 e2 d2 5b 00            	je	0x9106aab <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE.cold+0x2b>
 8b497c9: 48 83 fe 01                  	cmpq	$0x1, %rsi
 8b497cd: 74 0b                        	je	0x8b497da <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x1a>
 8b497cf: 66 83 7f 20 1b               	cmpw	$0x1b, 0x20(%rdi)
 8b497d4: 0f 84 a6 d2 5b 00            	je	0x9106a80 <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE.cold>
 8b497da: 48 89 f0                     	movq	%rsi, %rax
 8b497dd: c3                           	retq

0000000008ba73a4 <_ZN5clang7CodeGen12CodeGenTypes24arrangeGlobalDeclarationENS_10GlobalDeclE>:
 8ba73a4: 48 89 f0                     	movq	%rsi, %rax
 8ba73a7: 48 83 e0 f8                  	andq	$-0x8, %rax
 8ba73ab: 8b 40 1c                     	movl	0x1c(%rax), %eax
 8ba73ae: 83 c8 02                     	orl	$0x2, %eax
 8ba73b1: 83 e0 7f                     	andl	$0x7f, %eax
 8ba73b4: 83 f8 27                     	cmpl	$0x27, %eax
 8ba73b7: 75 07                        	jne	0x8ba73c0 <_ZN5clang7CodeGen12CodeGenTypes26arrangeFunctionDeclarationENS_10GlobalDeclE>
 8ba73b9: e9 42 f5 ff ff               	jmp	0x8ba6900 <_ZN5clang7CodeGen12CodeGenTypes29arrangeCXXStructorDeclarationENS_10GlobalDeclE>
 8ba73be: 66 90                        	nop

Disassembly of section .text.cold:

0000000009106a80 <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE.cold>:
 9106a80: 41 56                        	pushq	%r14
 9106a82: 53                           	pushq	%rbx
 9106a83: 50                           	pushq	%rax
 9106a84: 48 8b 4f 08                  	movq	0x8(%rdi), %rcx
 9106a88: 48 8b 81 c8 0b 00 00         	movq	0xbc8(%rcx), %rax
 9106a8f: 8b 91 a8 0b 00 00            	movl	0xba8(%rcx), %edx
 9106a95: 48 39 d0                     	cmpq	%rdx, %rax
 9106a98: 73 18                        	jae	0x9106ab2 <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE.cold+0x32>
 9106a9a: 48 8d 04 40                  	leaq	(%rax,%rax,2), %rax
 9106a9e: 48 c1 e0 03                  	shlq	$0x3, %rax
 9106aa2: 48 03 81 a0 0b 00 00         	addq	0xba0(%rcx), %rax
 9106aa9: eb 20                        	jmp	0x9106acb <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE.cold+0x4b>
 9106aab: 31 f6                        	xorl	%esi, %esi
 9106aad: e9 28 2d a4 ff               	jmp	0x8b497da <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x1a>
 9106ab2: 48 89 fb                     	movq	%rdi, %rbx
 9106ab5: 48 89 cf                     	movq	%rcx, %rdi
 9106ab8: 49 89 f6                     	movq	%rsi, %r14
 9106abb: be 01 00 00 00               	movl	$0x1, %esi
 9106ac0: e8 09 87 a4 ff               	callq	0x8b4f1ce <_ZN5clang12Preprocessor9PeekAheadEj>
 9106ac5: 48 89 df                     	movq	%rbx, %rdi
 9106ac8: 4c 89 f6                     	movq	%r14, %rsi
 9106acb: 66 83 78 10 14               	cmpw	$0x14, 0x10(%rax)
 9106ad0: 48 8d 64 24 08               	leaq	0x8(%rsp), %rsp
 9106ad5: 5b                           	popq	%rbx
 9106ad6: 41 5e                        	popq	%r14
 9106ad8: 0f 84 52 ab db fb            	je	0x4ec1630 <_ZN5clang6Parser30ParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE>
 9106ade: e9 f7 2c a4 ff               	jmp	0x8b497da <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x1a>
 9106ae3: 90                           	nop
 9106ae4: 66 66 66 66 66 66 2e 0f 1f 84 00 00 00 00 00 	nopw	%cs:(%rax,%rax)
 9106af3: 66 66 66 66 2e 0f 1f 84 00 00 00 00 00       	nopw	%cs:(%rax,%rax)
