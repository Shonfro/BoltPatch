
results/C-patch-a.elf:	file format elf64-x86-64

Disassembly of section .text:

0000000008b500c0 <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE>:
 8b500c0: 48 85 f6                     	testq	%rsi, %rsi
 8b500c3: 0f 84 e2 fe 5b 00            	je	0x910ffab <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE.cold+0x2b>
 8b500c9: 48 83 fe 01                  	cmpq	$0x1, %rsi
 8b500cd: 74 0b                        	je	0x8b500da <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x1a>
 8b500cf: 66 83 7f 20 1b               	cmpw	$0x1b, 0x20(%rdi)
 8b500d4: 0f 84 a6 fe 5b 00            	je	0x910ff80 <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE.cold>
 8b500da: 48 89 f0                     	movq	%rsi, %rax
 8b500dd: c3                           	retq

0000000008b9c540 <_ZN5clang7CodeGen12CodeGenTypes24arrangeGlobalDeclarationENS_10GlobalDeclE>:
 8b9c540: 48 89 f0                     	movq	%rsi, %rax
 8b9c543: 48 83 e0 f8                  	andq	$-0x8, %rax
 8b9c547: 8b 40 1c                     	movl	0x1c(%rax), %eax
 8b9c54a: 83 c8 02                     	orl	$0x2, %eax
 8b9c54d: 83 e0 7f                     	andl	$0x7f, %eax
 8b9c550: 83 f8 27                     	cmpl	$0x27, %eax
 8b9c553: 75 05                        	jne	0x8b9c55a <_ZN5clang7CodeGen12CodeGenTypes26arrangeFunctionDeclarationENS_10GlobalDeclE>
 8b9c555: e9 e6 f4 ff ff               	jmp	0x8b9ba40 <_ZN5clang7CodeGen12CodeGenTypes29arrangeCXXStructorDeclarationENS_10GlobalDeclE>

Disassembly of section .text.cold:

000000000910ff80 <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE.cold>:
 910ff80: 41 56                        	pushq	%r14
 910ff82: 53                           	pushq	%rbx
 910ff83: 50                           	pushq	%rax
 910ff84: 48 8b 4f 08                  	movq	0x8(%rdi), %rcx
 910ff88: 48 8b 81 c8 0b 00 00         	movq	0xbc8(%rcx), %rax
 910ff8f: 8b 91 a8 0b 00 00            	movl	0xba8(%rcx), %edx
 910ff95: 48 39 d0                     	cmpq	%rdx, %rax
 910ff98: 73 18                        	jae	0x910ffb2 <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE.cold+0x32>
 910ff9a: 48 8d 04 40                  	leaq	(%rax,%rax,2), %rax
 910ff9e: 48 c1 e0 03                  	shlq	$0x3, %rax
 910ffa2: 48 03 81 a0 0b 00 00         	addq	0xba0(%rcx), %rax
 910ffa9: eb 20                        	jmp	0x910ffcb <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE.cold+0x4b>
 910ffab: 31 f6                        	xorl	%esi, %esi
 910ffad: e9 28 01 a4 ff               	jmp	0x8b500da <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x1a>
 910ffb2: 48 89 fb                     	movq	%rdi, %rbx
 910ffb5: 48 89 cf                     	movq	%rcx, %rdi
 910ffb8: 49 89 f6                     	movq	%rsi, %r14
 910ffbb: be 01 00 00 00               	movl	$0x1, %esi
 910ffc0: e8 49 5a a4 ff               	callq	0x8b55a0e <_ZN5clang12Preprocessor9PeekAheadEj>
 910ffc5: 48 89 df                     	movq	%rbx, %rdi
 910ffc8: 4c 89 f6                     	movq	%r14, %rsi
 910ffcb: 66 83 78 10 14               	cmpw	$0x14, 0x10(%rax)
 910ffd0: 48 8d 64 24 08               	leaq	0x8(%rsp), %rsp
 910ffd5: 5b                           	popq	%rbx
 910ffd6: 41 5e                        	popq	%r14
 910ffd8: 0f 84 52 16 db fb            	je	0x4ec1630 <_ZN5clang6Parser30ParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE>
 910ffde: e9 f7 00 a4 ff               	jmp	0x8b500da <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x1a>
 910ffe3: 90                           	nop
 910ffe4: 66 66 66 66 66 66 2e 0f 1f 84 00 00 00 00 00 	nopw	%cs:(%rax,%rax)
 910fff3: 66 66 66 66 2e 0f 1f 84 00 00 00 00 00       	nopw	%cs:(%rax,%rax)
