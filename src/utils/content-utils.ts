import { type CollectionEntry, getCollection } from "astro:content";
import I18nKey from "@i18n/i18nKey";
import { i18n } from "@i18n/translation";
import { initPostIdMap } from "@utils/permalink-utils";
import { comparePublishedDatesDescending } from "@utils/post-date-utils";
import { getCategoryUrl, getPostUrl, getProjectArchiveUrl } from "@utils/url-utils";

/*
 * 프로젝트 전용 글(사용자 요청으로 블로그 목록에서 분리).
 * 이 카테고리의 글은 홈 목록, 아카이브, 카테고리·태그 위젯, 사이트 통계에서 빠지고
 * 프로젝트 상세 페이지(/projects/<id>/)에서만 모아 보인다. 글 페이지 자체는 그대로 만든다.
 */
export const PROJECT_ONLY_CATEGORIES = ["핵심 기술", "트러블슈팅"];

export function isProjectOnlyPost(post: {
	data: { category?: string | null; showInBlog?: boolean };
}): boolean {
	// showInBlog: true인 글은 카테고리와 상관없이 블로그 목록에도 보인다(사용자 요청으로 추가).
	if (post.data.showInBlog) return false;
	const category = post.data.category?.trim();
	return !!category && PROJECT_ONLY_CATEGORIES.includes(category);
}

// // Retrieve posts and sort them by publication date
async function getRawSortedPosts() {
	const allBlogPosts = await getCollection("posts", ({ data }) => {
		return import.meta.env.PROD ? data.draft !== true : true;
	});

	const sorted = allBlogPosts.sort((a, b) => {
		// 首先按置顶状态排序，置顶文章在前
		if (a.data.pinned && !b.data.pinned) {
			return -1;
		}
		if (!a.data.pinned && b.data.pinned) {
			return 1;
		}

		// 如果置顶状态相同，优先按 Priority 排序（数值越小越靠前）
		if (a.data.pinned && b.data.pinned) {
			const priorityA = a.data.priority;
			const priorityB = b.data.priority;
			if (priorityA !== undefined && priorityB !== undefined) {
				if (priorityA !== priorityB) {
					return priorityA - priorityB;
				}
			} else if (priorityA !== undefined) {
				return -1;
			} else if (priorityB !== undefined) {
				return 1;
			}
		}

		// 否则按发布日期排序
		return comparePublishedDatesDescending(
			a.data.published,
			b.data.published,
			a.id,
			b.id,
		);
	});
	return sorted;
}

export async function getSortedPosts() {
	const sorted = await getRawSortedPosts();

	// 이전/다음 글은 같은 묶음 안에서만 잇는다(사용자 요청으로 추가).
	// 블로그 글은 블로그 글끼리, 프로젝트 전용 글은 같은 프로젝트의 프로젝트 전용 글끼리.
	const groupKey = (post: CollectionEntry<"posts">) =>
		isProjectOnlyPost(post) ? `project:${post.data.project ?? ""}` : "blog";
	const groups = new Map<string, CollectionEntry<"posts">[]>();
	for (const post of sorted) {
		const key = groupKey(post);
		if (!groups.has(key)) groups.set(key, []);
		groups.get(key)?.push(post);
	}

	for (const group of groups.values()) {
		for (let i = 1; i < group.length; i++) {
			group[i].data.nextSlug = group[i - 1].id;
			group[i].data.nextTitle = group[i - 1].data.title;
		}
		for (let i = 0; i < group.length - 1; i++) {
			group[i].data.prevSlug = group[i + 1].id;
			group[i].data.prevTitle = group[i + 1].data.title;
		}
	}

	return sorted;
}

/** 블로그 목록에 보일 글만(프로젝트 전용 글 제외). 홈·통계에서 쓴다. */
export async function getSortedBlogPosts() {
	return (await getSortedPosts()).filter((post) => !isProjectOnlyPost(post));
}
export interface PostForList {
	id: string;
	data: CollectionEntry<"posts">["data"];
	url?: string; // 预计算的文章 URL
}
export async function getSortedPostsList(
	// 아카이브의 프로젝트별 보기에서만 true로 불러 프로젝트 전용 글까지 받는다.
	includeProjectOnly = false,
): Promise<PostForList[]> {
	const sortedFullPosts = await getRawSortedPosts();

	// 初始化文章 ID 映射（用于 permalink 功能）
	initPostIdMap(sortedFullPosts);

	// delete post.body，并预计算 URL
	// 프로젝트 전용 글은 아카이브·카테고리 바·랜덤 글에서 뺀다(사용자 요청).
	const sortedPostsList = sortedFullPosts
		.filter((post) => includeProjectOnly || !isProjectOnlyPost(post))
		.map((post) => ({
		id: post.id,
		data: post.data,
		url: getPostUrl(post),
	}));

	return sortedPostsList;
}
export interface Tag {
	name: string;
	count: number;
}

export async function getTagList(): Promise<Tag[]> {
	// 프로젝트 전용 글은 태그·카테고리 위젯에서 뺀다(사용자 요청).
	const allBlogPosts = await getCollection<"posts">("posts", ({ data }) => {
		return (
			(import.meta.env.PROD ? data.draft !== true : true) &&
			!isProjectOnlyPost({ data })
		);
	});

	const countMap: Record<string, number> = {};
	allBlogPosts.forEach((post: { data: { tags: string[] } }) => {
		post.data.tags.forEach((tag: string) => {
			if (!countMap[tag]) {
				countMap[tag] = 0;
			}
			countMap[tag]++;
		});
	});

	// sort tags
	const keys: string[] = Object.keys(countMap).sort((a, b) => {
		return a.toLowerCase().localeCompare(b.toLowerCase());
	});

	return keys.map((key) => ({ name: key, count: countMap[key] }));
}

export interface Category {
	name: string;
	count: number;
	url: string;
}

/*
 * 카테고리 표시 순서(사용자 요청): 게임 개발을 잘 보여 주는 것부터.
 * 만든 기록 → 구현 기술 → 게임 이론 → 기초 지식 → 회고. 여기 없는 카테고리는 맨 뒤에 가나다순으로 붙는다.
 */
const CATEGORY_ORDER = [
	"개발일지",
	"핵심 기술",
	"트러블슈팅",
	"언리얼 엔진",
	"게임 수학",
	"게임 물리",
	"게임 디자인",
	"알고리즘",
	"CS 지식",
	"회고",
];

function categoryRank(name: string): number {
	const index = CATEGORY_ORDER.indexOf(name);
	return index === -1 ? CATEGORY_ORDER.length : index;
}

export async function getCategoryList(): Promise<Category[]> {
	// 프로젝트 전용 글은 태그·카테고리 위젯에서 뺀다(사용자 요청).
	const allBlogPosts = await getCollection<"posts">("posts", ({ data }) => {
		return (
			(import.meta.env.PROD ? data.draft !== true : true) &&
			!isProjectOnlyPost({ data })
		);
	});
	const count: Record<string, number> = {};
	allBlogPosts.forEach((post: { data: { category: string | null } }) => {
		if (!post.data.category) {
			const ucKey = i18n(I18nKey.uncategorized);
			count[ucKey] = count[ucKey] ? count[ucKey] + 1 : 1;
			return;
		}

		const categoryName =
			typeof post.data.category === "string"
				? post.data.category.trim()
				: String(post.data.category).trim();

		count[categoryName] = count[categoryName] ? count[categoryName] + 1 : 1;
	});

	const lst = Object.keys(count).sort((a, b) => {
		const rankDiff = categoryRank(a) - categoryRank(b);
		if (rankDiff !== 0) return rankDiff;
		return a.toLowerCase().localeCompare(b.toLowerCase());
	});

	const ret: Category[] = [];
	for (const c of lst) {
		ret.push({
			name: c,
			count: count[c],
			url: getCategoryUrl(c),
		});
	}
	return ret;
}

export interface ProjectCategory {
	id: string;
	name: string;
	count: number;
	url: string;
}

/**
 * 카테고리 바 둘째 줄에 쓰는 프로젝트 목록(사용자 요청으로 추가).
 * 프로젝트를 고르면 핵심 기술·트러블슈팅까지 모두 보이므로 개수에도 넣는다.
 * 글이 없는 프로젝트는 빼고, 순서는 프로젝트 목록 페이지와 같다.
 */
export async function getProjectCategoryList(): Promise<ProjectCategory[]> {
	const posts = await getRawSortedPosts();
	const projects = await getCollection(
		"projects",
		({ data }) => import.meta.env.DEV || !data.draft,
	);
	return projects
		.sort((a, b) => a.data.order - b.data.order)
		.map(({ id, data }) => ({
			id,
			// "딱대 (Justick)"처럼 괄호로 붙인 다른 이름은 버튼에서 뗀다.
			name: data.title.replace(/\s*\([^)]*\)\s*$/, ""),
			count: posts.filter((post) => post.data.project === id).length,
			url: getProjectArchiveUrl(id),
		}))
		.filter((project) => project.count > 0);
}

/**
 * 对文本进行分词，支持中英文混合
 *
 * - 优先使用 Intl.Segmenter（在支持的运行时中效果更好）
 * - 在不支持 Segmenter 的环境（如部分 Node 运行时）下
 *   回退到基于正则的简单分词，以避免构建报错
 * - 过滤标点和空白，英文统一小写
 */
function tokenize(text: string): Set<string> {
	const tokens = new Set<string>();

	const hasSegmenter =
		typeof Intl !== "undefined" &&
		"Segmenter" in Intl &&
		typeof (Intl as unknown as { Segmenter?: unknown }).Segmenter ===
			"function";

	if (!hasSegmenter) {
		const basicTokens = text
			.toLowerCase()
			.split(/[\s\p{P}]+/gu)
			.filter(Boolean);
		for (const t of basicTokens) {
			tokens.add(t);
		}
		return tokens;
	}

	const segmenter = new (
		Intl as unknown as {
			Segmenter: new (
				locale: string,
				options: { granularity: string },
			) => {
				segment: (
					text: string,
				) => Iterable<{ segment: unknown; isWordLike: boolean | undefined }>;
			};
		}
	).Segmenter("zh", {
		granularity: "word",
	});
	for (const { segment, isWordLike } of segmenter.segment(text)) {
		if (!isWordLike) {
			continue;
		}
		tokens.add((segment as string).toLowerCase());
	}
	return tokens;
}

/**
 * 计算两个集合的 Jaccard 相似度
 */
function jaccardSimilarity(a: Set<string>, b: Set<string>): number {
	if (a.size === 0 && b.size === 0) {
		return 0;
	}
	let intersection = 0;
	for (const item of a) {
		if (b.has(item)) {
			intersection++;
		}
	}
	const union = a.size + b.size - intersection;
	return union === 0 ? 0 : intersection / union;
}

/**
 * 计算标签的 IDF（逆文档频率）权重
 * 稀有标签（出现频率低）获得更高权重，常见标签权重更低
 * IDF(tag) = log(N / (1 + df(tag)))，N = 总文章数，df = 包含该标签的文章数
 */
function computeTagIDF(
	allPosts: { data: { tags?: string[] } }[],
): Map<string, number> {
	const tagDF = new Map<string, number>();
	const N = allPosts.length;

	for (const post of allPosts) {
		const tags = post.data.tags || [];
		for (const tag of tags) {
			tagDF.set(tag, (tagDF.get(tag) || 0) + 1);
		}
	}

	const tagIDF = new Map<string, number>();
	for (const [tag, df] of tagDF) {
		tagIDF.set(tag, Math.log(N / (1 + df)));
	}
	return tagIDF;
}

/**
 * 计算 IDF 加权标签相似度
 * 对共有标签的 IDF 值求和，归一化到 [0, 1]
 */
function idfWeightedTagSimilarity(
	currentTags: string[],
	candidateTags: string[],
	tagIDF: Map<string, number>,
): number {
	if (currentTags.length === 0 || candidateTags.length === 0) {
		return 0;
	}

	const candidateSet = new Set(candidateTags);
	let intersectionWeight = 0;
	let currentTotalWeight = 0;

	for (const tag of currentTags) {
		const idf = tagIDF.get(tag) ?? 0;
		currentTotalWeight += idf;
		if (candidateSet.has(tag)) {
			intersectionWeight += idf;
		}
	}

	return currentTotalWeight === 0 ? 0 : intersectionWeight / currentTotalWeight;
}

/**
 * 获取相关文章推荐 — 多算法加权评分
 *
 * 评分维度（权重可通过 relatedPostsConfig.weights 配置）：
 * - tagSimilarity: 标签相似度（Jaccard 或 IDF 加权）
 * - titleSimilarity: 标题分词 Jaccard 相似度
 * - descriptionSimilarity: 描述文本分词相似度
 * - categoryMatch: 同分类加分
 * - freshness: 时间新鲜度（指数衰减）
 *
 * 总分 = Σ(维度分数 × 权重) / Σ权重
 */
export async function getRelatedPosts(
	currentPost: CollectionEntry<"posts">,
	maxCount = 5,
): Promise<PostForList[]> {
	const { relatedPostsConfig } = await import("../config/index.js");
	const weights = relatedPostsConfig.weights ?? {};
	const halfLife = relatedPostsConfig.freshnessHalfLife ?? 180;

	const w = {
		tagSimilarity: weights.tagSimilarity ?? 1.0,
		titleSimilarity: weights.titleSimilarity ?? 0.6,
		descriptionSimilarity: weights.descriptionSimilarity ?? 0.4,
		categoryMatch: weights.categoryMatch ?? 0.3,
		freshness: weights.freshness ?? 0.2,
		useIDF: weights.tagIDF ?? true,
	};

	const allPosts = await getCollection<"posts">("posts", ({ data }) => {
		return import.meta.env.PROD ? data.draft !== true : true;
	});

	// 排除自身和加密文章
	// 블로그 글에는 프로젝트 전용 글을 추천하지 않는다(사용자 요청).
	const currentIsProjectOnly = isProjectOnlyPost(currentPost);
	const candidates = allPosts.filter(
		(p) =>
			p.id !== currentPost.id &&
			!p.data.password &&
			(currentIsProjectOnly || !isProjectOnlyPost(p)),
	);

	if (candidates.length === 0) return [];

	const currentTags = currentPost.data.tags || [];
	const currentTokens = tokenize(currentPost.data.title);
	const currentDesc = tokenize(currentPost.data.description || "");
	const currentCategory = currentPost.data.category || "";
	const now = Date.now();

	// 预计算标签 IDF
	const tagIDF = w.useIDF ? computeTagIDF(allPosts) : new Map<string, number>();

	// 权重总和（用于归一化）
	const totalWeight =
		w.tagSimilarity +
		w.titleSimilarity +
		w.descriptionSimilarity +
		w.categoryMatch +
		w.freshness;

	const scored = candidates.map((post) => {
		const postTags = post.data.tags || [];

		// 标签相似度
		let tagScore: number;
		if (w.useIDF && currentTags.length > 0 && postTags.length > 0) {
			tagScore = idfWeightedTagSimilarity(currentTags, postTags, tagIDF);
		} else {
			tagScore = jaccardSimilarity(new Set(currentTags), new Set(postTags));
		}

		// 标题相似度
		const postTokens = tokenize(post.data.title);
		const titleScore = jaccardSimilarity(currentTokens, postTokens);

		// 描述相似度
		const postDesc = tokenize(post.data.description || "");
		const descScore = jaccardSimilarity(currentDesc, postDesc);

		// 分类匹配
		const postCategory = post.data.category || "";
		const catScore =
			currentCategory && postCategory && currentCategory === postCategory
				? 1
				: 0;

		// 时间新鲜度（指数衰减，半衰期可配）
		const daysSincePublished =
			(now - new Date(post.data.published).getTime()) / (1000 * 60 * 60 * 24);
		const freshnessScore = Math.exp(
			(-Math.LN2 * daysSincePublished) / halfLife,
		);

		// 加权总分（归一化到 [0, 1]）
		const totalScore =
			totalWeight === 0
				? 0
				: (tagScore * w.tagSimilarity +
						titleScore * w.titleSimilarity +
						descScore * w.descriptionSimilarity +
						catScore * w.categoryMatch +
						freshnessScore * w.freshness) /
					totalWeight;

		return { post, totalScore, tagScore };
	});

	// 按总分降序排列
	scored.sort((a, b) => b.totalScore - a.totalScore);

	// 优先取有标签匹配的，不足时从剩余候选中补充
	const withTagMatch = scored.filter((s) => s.tagScore > 0);
	const withoutTagMatch = scored.filter((s) => s.tagScore === 0);

	const result: PostForList[] = [];

	for (const s of withTagMatch) {
		if (result.length >= maxCount) break;
		result.push({ id: s.post.id, data: s.post.data });
	}

	for (const s of withoutTagMatch) {
		if (result.length >= maxCount) break;
		result.push({ id: s.post.id, data: s.post.data });
	}

	return result;
}
