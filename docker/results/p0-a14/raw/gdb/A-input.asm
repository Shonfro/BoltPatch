
workload/clang-debug:	file format elf64-x86-64

Disassembly of section .text:

000000000250e110 <_ZN5clang7CodeGen12CodeGenTypes24arrangeGlobalDeclarationENS_10GlobalDeclE>:
 250e110: 48 89 f0                     	movq	%rsi, %rax
 250e113: 48 83 e0 f8                  	andq	$-0x8, %rax
 250e117: 8b 40 1c                     	movl	0x1c(%rax), %eax
 250e11a: 83 c8 02                     	orl	$0x2, %eax
 250e11d: 83 e0 7f                     	andl	$0x7f, %eax
 250e120: 83 f8 27                     	cmpl	$0x27, %eax
 250e123: 0f 85 87 f1 ff ff            	jne	0x250d2b0 <_ZN5clang7CodeGen12CodeGenTypes26arrangeFunctionDeclarationENS_10GlobalDeclE>
 250e129: e9 22 e4 ff ff               	jmp	0x250c550 <_ZN5clang7CodeGen12CodeGenTypes29arrangeCXXStructorDeclarationENS_10GlobalDeclE>
 250e12e: 66 90                        	nop

0000000004ec15c0 <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE>:
 4ec15c0: 48 85 f6                     	testq	%rsi, %rsi
 4ec15c3: 74 38                        	je	0x4ec15fd <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x3d>
 4ec15c5: 48 83 fe 01                  	cmpq	$0x1, %rsi
 4ec15c9: 74 34                        	je	0x4ec15ff <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x3f>
 4ec15cb: 66 83 7f 20 1b               	cmpw	$0x1b, 0x20(%rdi)
 4ec15d0: 75 2d                        	jne	0x4ec15ff <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x3f>
 4ec15d2: 41 56                        	pushq	%r14
 4ec15d4: 53                           	pushq	%rbx
 4ec15d5: 50                           	pushq	%rax
 4ec15d6: 48 8b 4f 08                  	movq	0x8(%rdi), %rcx
 4ec15da: 48 8b 81 c8 0b 00 00         	movq	0xbc8(%rcx), %rax
 4ec15e1: 8b 91 a8 0b 00 00            	movl	0xba8(%rcx), %edx
 4ec15e7: 48 39 d0                     	cmpq	%rdx, %rax
 4ec15ea: 73 17                        	jae	0x4ec1603 <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x43>
 4ec15ec: 48 8d 04 40                  	leaq	(%rax,%rax,2), %rax
 4ec15f0: 48 c1 e0 03                  	shlq	$0x3, %rax
 4ec15f4: 48 03 81 a0 0b 00 00         	addq	0xba0(%rcx), %rax
 4ec15fb: eb 1f                        	jmp	0x4ec161c <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x5c>
 4ec15fd: 31 f6                        	xorl	%esi, %esi
 4ec15ff: 48 89 f0                     	movq	%rsi, %rax
 4ec1602: c3                           	retq
 4ec1603: 48 89 fb                     	movq	%rdi, %rbx
 4ec1606: 48 89 cf                     	movq	%rcx, %rdi
 4ec1609: 49 89 f6                     	movq	%rsi, %r14
 4ec160c: be 01 00 00 00               	movl	$0x1, %esi
 4ec1611: e8 6a 06 29 01               	callq	0x6151c80 <_ZN5clang12Preprocessor9PeekAheadEj>
 4ec1616: 48 89 df                     	movq	%rbx, %rdi
 4ec1619: 4c 89 f6                     	movq	%r14, %rsi
 4ec161c: 66 83 78 10 14               	cmpw	$0x14, 0x10(%rax)
 4ec1621: 48 8d 64 24 08               	leaq	0x8(%rsp), %rsp
 4ec1626: 5b                           	popq	%rbx
 4ec1627: 41 5e                        	popq	%r14
 4ec1629: 75 d4                        	jne	0x4ec15ff <_ZN5clang6Parser33tryParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE+0x3f>
 4ec162b: e9 00 00 00 00               	jmp	0x4ec1630 <_ZN5clang6Parser30ParseCXXPackIndexingExpressionENS_12ActionResultIPNS_4ExprELb1EEE>
